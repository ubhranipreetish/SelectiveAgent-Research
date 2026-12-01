# SelectiveAgent research architecture

```mermaid
flowchart LR
    A[Public goal, evidence and tool menus] --> B[Local Qwen3-4B proposal]
    A --> D[Deterministic proposer]
    B --> C[Shared public retry trigger]
    A --> C
    C --> E[Generic retry or public diagnostic feedback]
    B --> F[Fixed candidate selector and public verifier]
    D --> F
    E --> F
    F --> G[Act, ask once or abstain]
    G --> H[Simulated execution with permission checks]
    I[Private task truth and reply rules] --> H
    H --> J[Evaluator verdict and cost]
    I --> K[Hindsight route references]
    B --> K
    D --> K
    E --> K
    K --> L[Generation and selection gaps]
    J --> L
```

Phase I used a fixed proposal and selective policy against B4. Phase II analyzed the locked outcomes and capacity ceilings. Phase III tested the retry alternatives with the same initial proposal. Private state and verdicts enter execution and evaluation only.
