# B92 Quantum Key Distribution

> Simulate the B92 QKD protocol (Bennett, 1992). A simplified version of BB84 using only 2 non-orthogonal states (|0> and |+>) instead of 4. Bob's conclusive measurements yield key bits. Simpler but lower key rate than BB84.

## At a glance

| | |
|---|---|
| Slug | `b92-qkd` |
| Qubits | 8 |
| Industries | cryptography |
| Techniques | gate |
| Difficulty | intermediate |
| Computation model | gate |
| Access | `open` |
| License | Apache-2.0 |

## Circuit

_Coming soon — runnable implementation pending._

## How to run

### Python SDK

```python
from openqc import OpenQC

qc = OpenQC(api_key="oqc_...")           # see openqc.io → Settings → API Keys
result = qc.algorithm.run("b92-qkd", input_data={})
print(result)
```

`input_data` is required (use `{}` if the algorithm takes no parameters).
`run()` polls until the job completes; pass `wait=False` to return the job id immediately.

### HTTP API

```bash
curl -X POST https://openqc.io/v1/jobs/algorithms/b92-qkd/run \
  -H "Authorization: Bearer $OPENQC_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"input_data": {}, "backend": "auto"}'
```

Returns a job id; poll `GET /v1/jobs/{job_id}` until `status=completed`.

### CLI

A dedicated `openqc algorithm run ...` command is on the roadmap (Phase 9). Until then, use the SDK or HTTP examples above.

## References

- https://doi.org/10.1103/PhysRevLett.68.3121

---
Maintained by the OpenQC team. See [CONTRIBUTING.md](https://github.com/openqc-io/algorithms-index/blob/main/CONTRIBUTING.md) for how to propose changes.
