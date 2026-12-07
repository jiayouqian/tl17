import os
for k, v in os.environ.items():
    if 'proxy' in k.lower() or 'PROXY' in k:
        print(f'{k}={v}')
print('---done---')
