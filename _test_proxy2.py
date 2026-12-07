import os
for k, v in os.environ.items():
    if 'PROXY' in k or 'proxy' in k or 'ICUBE' in k:
        print(f'{k}={v}')
