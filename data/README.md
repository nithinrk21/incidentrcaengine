# Synthetic Dataset

IncidentGraph uses a deterministic synthetic dataset that models a believable e-commerce and platform engineering environment. The data is not real production data.

The seed process creates:

- 32 services with explicit upstream and downstream dependencies
- APIs exposed by customer-facing and platform services
- Databases and infrastructure nodes tied to specific workloads
- Teams and technology stacks for ownership and architecture context
- Deployments that occur before incident timestamps
- Incident scenarios such as Redis degradation, bad deployments, database saturation, Kafka lag, region failure, provider outage, and API timeout cascades

The generator is deterministic so the same IDs, timestamps, and relationships are produced on every seed run.
