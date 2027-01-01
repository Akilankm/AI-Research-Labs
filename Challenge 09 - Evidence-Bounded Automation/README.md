# Evidence-bounded automation

A confidence threshold is a selection rule, not a statistical claim about accepted decisions. For fixed selection rules evaluated against independent representative holdout data, a one-sided exact binomial upper confidence limit can bound the error proportion *among accepted cases*. With zero observed errors in n accepted cases, upper bound = 1 - delta^(1/n), where delta is one-sided error probability. For m prespecified thresholds, use delta/m per bound (Bonferroni simultaneous coverage) before selecting the highest coverage passing a pre-agreed risk budget.

Toy data: 500 labeled synthetic decisions, 30 above .95, another 370 above .70, no errors among these 400, and 12 errors among remaining 100. Two fixed thresholds. For 95% simultaneous confidence, each upper bound uses delta=.025. Threshold .95, zero/30 errors, upper 11.57%, 6% coverage. Threshold .70, zero/400, upper ~0.92%, 80% coverage. Only .70 meets the illustrative 1% risk target. These are deliberately constructed counts, not a result measuring a real classifier. The observed upper bounds are valid under the stated assumptions, not a guarantee on every case or real-world deployment.

```bash
python3 -m unittest -v
python3 lab.py
```

Input: representative independently sampled cases with verified ground truth, fixed candidate policies, decision scores, business error budget. Process: compute coverage and accepted-case empirical error, simultaneous conservative upper bounds, choose high-coverage candidate meeting the target or abstain and gather evidence. Output: evidence-backed release gate and review-queue demand forecast. Customer: owners of enterprise decision-support workflows. Value: prevent release claims based on tiny zero-error samples; make coverage/reliability tradeoffs explicit. Career leverage: translate model evaluation into auditable automation design.

Limitations: iid holdout observations, fixed policies, reliable binary labels, stable target distribution. Conditional accepted error is not whole-population error; no subgroup guarantee; clustered, shifted, adaptive or repeatedly reused test data invalidate naive claims. Operational governance, harm-specific evaluation, human escalation and calibration monitoring are still needed. Real deployment needs conservative thresholds and review in regulated contexts. This is basic exact binomial inference with a multiple-testing correction, NOT an implementation of conformal risk control. For richer calibration see Learn then Test and conformal risk control. No actual model or real customer data used.

Sources:
- https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm
- https://arxiv.org/abs/2110.01052
- https://proceedings.mlr.press/v97/geifman19a.html
