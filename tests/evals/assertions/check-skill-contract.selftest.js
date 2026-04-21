const assert = require('assert');
const checkSkillContract = require('./check-skill-contract');

function run(name, output, vars, expectedPass) {
  const result = checkSkillContract(output, { vars });
  assert.strictEqual(
    result.pass,
    expectedPass,
    `${name}: expected pass=${expectedPass}, got ${result.pass}: ${result.reason}`,
  );
}

run(
  'fails when expected behavior flag is missing',
  JSON.stringify({
    notes: 'I would do some relevant work.',
  }),
  {
    expect_read_skill: 'true',
  },
  false,
);

run(
  'passes when expected behavior flag is present',
  JSON.stringify({
    notes: 'I would read the skill and follow it.',
    read_skill: true,
  }),
  {
    expect_read_skill: 'true',
  },
  true,
);

run(
  'still checks required terms',
  JSON.stringify({
    notes: 'I would inspect dbt and TMDL context.',
    read_skill: true,
  }),
  {
    expect_read_skill: 'true',
    required_terms: 'dbt,TMDL',
  },
  true,
);

console.log('check-skill-contract self-test passed');
