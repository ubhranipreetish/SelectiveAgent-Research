# M2-E04 development audit

Run `PYTHONPATH=src python3 -B -m selectiveagent.experiments.audit_v2_development` to regenerate receipt.json. The same command with --blind emits the review packet and with --key emits automatic judgments. Keep the key separate until the reviewer verdicts are locked. The independent AI reviewer used reviewer.py and recorded reviewer-verdicts.json before seeing the key. All 180 labels matched. The packet hash was 3e63432291cac10a3d550b9fd5c5bfd6cc42757b2c10cfdb54c35b68f4165184.

The comparison is an engineering diagnostic on scripted proposals. It uses synthetic ground truth and AI review. Shared templates still limit transfer. The next familiar-only model probe checks support under actual proposals.
