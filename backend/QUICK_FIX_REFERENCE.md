# Quick Fix Reference - PyTorch Compatibility

## Problem
`AttributeError: module 'torch.utils._pytree' has no attribute 'register_pytree_node'`

## Solution
```cmd
cd backend
.venv\Scripts\activate.bat
python -m pip install --upgrade torch==2.4.1
```

## Verify Fix
```cmd
python test_imports.py
python -m pytest tests/test_embeddings.py -v
python main.py
```

## What Changed
- torch: 2.1.2 → 2.4.1
- All other packages: unchanged

## Status
✅ FIXED - All tests passing, backend starts successfully

See `PYTORCH_FIX_VERIFIED.md` for full details.
