"""Minimal JSON Schema validator (stdlib only).

Supports the subset used by schemas/*.json. Any keyword outside the supported set raises
SchemaError, so a schema can never silently become weaker than it looks.
"""
import re

ANNOTATIONS = {"$schema", "$id", "title", "description", "$defs", "default", "examples", "$comment"}
SUPPORTED = {"type", "enum", "const", "pattern", "minLength", "maxLength", "minimum", "maximum",
             "minItems", "maxItems", "uniqueItems", "items", "properties", "required",
             "additionalProperties", "$ref", "oneOf", "anyOf", "allOf"}


class SchemaError(Exception):
    pass


def _type_ok(inst, t):
    if t == "string":
        return isinstance(inst, str)
    if t == "integer":
        return isinstance(inst, int) and not isinstance(inst, bool)
    if t == "number":
        return isinstance(inst, (int, float)) and not isinstance(inst, bool)
    if t == "boolean":
        return isinstance(inst, bool)
    if t == "null":
        return inst is None
    if t == "array":
        return isinstance(inst, list)
    if t == "object":
        return isinstance(inst, dict)
    raise SchemaError("unknown type %r" % t)


def _resolve(ref, root):
    if not ref.startswith("#/"):
        raise SchemaError("only local $ref supported: %s" % ref)
    node = root
    for part in ref[2:].split("/"):
        if part not in node:
            raise SchemaError("unresolvable $ref %s" % ref)
        node = node[part]
    return node


def validate(inst, schema, root=None, path="$"):
    """Return a list of human-readable error strings (empty = valid)."""
    root = root if root is not None else schema
    errs = []
    for k in schema:
        if k not in SUPPORTED and k not in ANNOTATIONS:
            raise SchemaError("unsupported schema keyword %r at %s" % (k, path))
    if "$ref" in schema:
        return validate(inst, _resolve(schema["$ref"], root), root, path)
    if "allOf" in schema:
        for s in schema["allOf"]:
            errs += validate(inst, s, root, path)
    if "anyOf" in schema:
        trials = [validate(inst, s, root, path) for s in schema["anyOf"]]
        if not any(len(t) == 0 for t in trials):
            best = min(trials, key=len)
            errs.append("%s: matches none of anyOf (closest: %s)" % (path, best[0] if best else "?"))
    if "oneOf" in schema:
        ok = [s for s in schema["oneOf"] if not validate(inst, s, root, path)]
        if len(ok) != 1:
            errs.append("%s: must match exactly one of oneOf (matched %d)" % (path, len(ok)))
    if "type" in schema:
        ts = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_type_ok(inst, t) for t in ts):
            errs.append("%s: expected %s, got %s" % (path, "/".join(ts), type(inst).__name__))
            return errs
    if "const" in schema and inst != schema["const"]:
        errs.append("%s: must equal %r" % (path, schema["const"]))
    if "enum" in schema and inst not in schema["enum"]:
        errs.append("%s: %r not in %s" % (path, inst, schema["enum"]))
    if isinstance(inst, str):
        if "minLength" in schema and len(inst) < schema["minLength"]:
            errs.append("%s: shorter than %d" % (path, schema["minLength"]))
        if "maxLength" in schema and len(inst) > schema["maxLength"]:
            errs.append("%s: longer than %d (%d)" % (path, schema["maxLength"], len(inst)))
        if "pattern" in schema and not re.search(schema["pattern"], inst):
            errs.append("%s: %r does not match %s" % (path, inst, schema["pattern"]))
    if isinstance(inst, (int, float)) and not isinstance(inst, bool):
        if "minimum" in schema and inst < schema["minimum"]:
            errs.append("%s: below minimum %s" % (path, schema["minimum"]))
        if "maximum" in schema and inst > schema["maximum"]:
            errs.append("%s: above maximum %s" % (path, schema["maximum"]))
    if isinstance(inst, list):
        if "minItems" in schema and len(inst) < schema["minItems"]:
            errs.append("%s: fewer than %d items" % (path, schema["minItems"]))
        if "maxItems" in schema and len(inst) > schema["maxItems"]:
            errs.append("%s: more than %d items" % (path, schema["maxItems"]))
        if schema.get("uniqueItems"):
            seen = []
            for x in inst:
                if x in seen:
                    errs.append("%s: duplicate item %r" % (path, x))
                seen.append(x)
        if "items" in schema:
            for i, x in enumerate(inst):
                errs += validate(x, schema["items"], root, "%s[%d]" % (path, i))
    if isinstance(inst, dict):
        for r in schema.get("required", []):
            if r not in inst:
                errs.append("%s: missing required %r" % (path, r))
        props = schema.get("properties", {})
        for k, v in inst.items():
            if k in props:
                errs += validate(v, props[k], root, "%s.%s" % (path, k))
            else:
                ap = schema.get("additionalProperties", True)
                if ap is False:
                    errs.append("%s: unexpected property %r" % (path, k))
                elif isinstance(ap, dict):
                    errs += validate(v, ap, root, "%s.%s" % (path, k))
    return errs
