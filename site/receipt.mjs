export function transform(lines, sites, repaired) {
  const out = [...lines];
  const insertions = sites.map((line, i) => [line, `# receipt audit comment ${i + 1}`]);
  if (repaired) insertions.reverse();
  for (const [line, comment] of insertions) out.splice(line - 1, 0, comment);
  return out.join('\n') + '\n';
}
export function classify(receipt) {
  if (receipt.expected_line === null) return 'unverified';
  return receipt.strict_correct ? 'aligned' : 'drift';
}
