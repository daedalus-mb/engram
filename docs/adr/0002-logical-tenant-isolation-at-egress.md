# One Vault, many Tenants, isolated at Egress

A single Vault can hold Nodes for many **Tenants**. Every Node declares exactly one Tenant and an ACL, and isolation is enforced logically at the Egress Gate when agents read or search. It is not enforced through filesystem or Git boundaries. Solo and single-team Vaults use one `default` Tenant. We chose this so that one Vault, one schema and one set of Projections can serve several teams or customers without duplicating the governance machinery.

## Consequences

- Anyone with read access to the Git repository can read every Tenant's Nodes. Human collaborators who must not see each other's knowledge need **separate Vaults**; Tenant isolation protects agent reads only.
- Every Egress path (read, search and graph traversal) must apply the Tenant check, and any new retrieval route must go through Egress rather than reading files directly.
