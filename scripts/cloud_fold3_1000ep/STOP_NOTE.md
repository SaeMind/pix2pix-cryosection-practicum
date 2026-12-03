# STOP NOTE: fold 3 1000-epoch run (local MPS run, `~/Data/out_fold3_1000ep`)

- **Status:** run paused by the investigator on Thu Dec 3 2026. Verified from `date` at 10:04 CST (10:04:16 CST at first check): no training process was running (`pgrep -fl train_fold3_1000ep` empty; PID 57676 not present). The exact stop time and mechanism are **UNVERIFIED**: no kill was issued from this session, and the last file writes (`ckpt_latest.pt`, `history.csv`) are at 10:02:10 CST.
- **Stopped at epoch 125.** `history.csv` last row is epoch 125 (272.5 s); `ckpt_latest.pt` stores `epoch = 125`.
- **Resumes:** the run was resumed from `ckpt_latest.pt` at epoch 121 (the last launch; `run_info.json` mtime 09:40:56 CST on Dec 3, so about 09:40 is consistent, but the log has no timestamps and the exact time is **UNVERIFIED**). `~/Data/train_fold3.log` also shows two earlier resumes, after epoch 118 and after epoch 119, so the run was restarted three times in total, not once.
- **Scoring:** no snapshot or final checkpoint of this run has been scored on the fold 3 test donor. Validation L1 in `history.csv` is the only evaluation so far.
- **Any scoring after a restart requires a rule file locked first** (before any test-donor number is produced).
- **Fold 5 remains the only confirmatory fold.**
- Config `scripts/cloud_fold3_1000ep/config_fold3_1000ep.json` is unchanged (SHA-256 d569084893b626c7cc3ad42df6260767351862174b0dc79550591b2ccac73b50). `run_info.json` embeds an identical `cfg` but has no config-hash field.
