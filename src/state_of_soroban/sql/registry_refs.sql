SELECT
    c.contract_id,
    c.network,
    c.repo,
    r.stars,
    r.is_fork,
    r.pushed_at::date AS pushed,
    array_agg(DISTINCT c.path) AS paths
FROM repo_contract_refs AS c
INNER JOIN repos AS r ON c.repo = r.full_name AND r.is_soroban
GROUP BY c.contract_id, c.network, c.repo, r.stars, r.is_fork, r.pushed_at
