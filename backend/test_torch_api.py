import torch
print('torch version:', torch.__version__)
print('has register_pytree_node:', hasattr(torch.utils._pytree, 'register_pytree_node'))
print('has _register_pytree_node:', hasattr(torch.utils._pytree, '_register_pytree_node'))
