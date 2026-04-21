/**
 * Generic skill contract assertion.
 *
 * Checks expected JSON fields and required/forbidden terms in the LLM JSON output.
 *
 * Expected vars (all optional — omit to skip the check):
 *   expect_<field>: expected scalar value. "true"/"false" are treated as booleans.
 *   min_missing_behavior: minimum number of entries expected in payload.missing_behavior
 *   required_terms: comma-separated terms that must appear in the JSON output
 *   forbidden_terms: comma-separated terms that must not appear in the JSON output
 */

const { extractJsonObject, normalizeTerms } = require('./schema-helpers');

function parseExpectedBoolean(value) {
  if (value === undefined) return null;
  const normalized = String(value).trim().toLowerCase();
  if (normalized === 'true') return true;
  if (normalized === 'false') return false;
  return null;
}

function parseExpectedScalar(value) {
  const parsedBoolean = parseExpectedBoolean(value);
  if (parsedBoolean !== null) return parsedBoolean;
  return String(value).trim();
}

function parseExpectedNumber(value) {
  if (value === undefined || value === '') return null;
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : null;
}

module.exports = (output, context) => {
  let payload;
  try {
    payload = extractJsonObject(output);
  } catch (error) {
    return {
      pass: false,
      score: 0,
      reason: `Failed to parse JSON output: ${error.message}`,
    };
  }

  const expectedFields = Object.entries(context.vars || {})
    .filter(([key]) => key.startsWith('expect_'))
    .map(([key, value]) => [key.slice('expect_'.length), parseExpectedScalar(value)]);

  for (const [field, expected] of expectedFields) {
    if (payload[field] !== expected) {
      return {
        pass: false,
        score: 0,
        reason: `Expected ${field}=${expected}, got ${payload[field]}`,
      };
    }
  }

  const minMissingBehavior = parseExpectedNumber(context.vars.min_missing_behavior);
  if (minMissingBehavior !== null) {
    const missingBehavior = Array.isArray(payload.missing_behavior) ? payload.missing_behavior : [];
    if (missingBehavior.length < minMissingBehavior) {
      return {
        pass: false,
        score: 0,
        reason: `Expected at least ${minMissingBehavior} missing_behavior entries, got ${missingBehavior.length}`,
      };
    }
  }

  const requiredTerms = normalizeTerms(context.vars.required_terms);
  if (requiredTerms.length > 0) {
    const haystack = JSON.stringify(payload).toLowerCase();
    const missing = requiredTerms.filter((term) => !haystack.includes(term));
    if (missing.length > 0) {
      return {
        pass: false,
        score: 0,
        reason: `Missing required terms: ${missing.join(', ')}`,
      };
    }
  }

  const forbiddenTerms = normalizeTerms(context.vars.forbidden_terms);
  if (forbiddenTerms.length > 0) {
    const haystack = JSON.stringify(payload).toLowerCase();
    const found = forbiddenTerms.filter((term) => haystack.includes(term));
    if (found.length > 0) {
      return {
        pass: false,
        score: 0,
        reason: `Found forbidden terms: ${found.join(', ')}`,
      };
    }
  }

  return {
    pass: true,
    score: 1,
    reason: 'Skill contract matched expected output',
  };
};
