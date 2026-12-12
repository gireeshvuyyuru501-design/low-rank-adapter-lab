import numpy as np


def run(data):
    rank, steps = data['rank'], data['steps']
    if not 1 <= rank <= 8 or not 0 <= steps <= 2000 or not 0 < data['rate'] <= 0.5:
        raise ValueError('Rank 1–8, steps 0–2000, learning rate (0, 0.5]')
    rng = np.random.default_rng(data['seed'])
    features = rng.normal(size=(400,32))
    base = rng.normal(size=(32,8))
    target = base + rng.normal(size=(32,2)) @ rng.normal(size=(2,8))
    labels = features @ target
    left = rng.normal(scale=.1,size=(32,rank))
    right = np.zeros((rank,8))
    train = features[:300]
    for _ in range(steps):
        residual = train @ (base + left @ right) - labels[:300]
        gradient = train.T @ residual / (len(train) * labels.shape[1])
        gradient /= max(1.0, np.linalg.norm(gradient))
        left_grad = gradient @ right.T
        right -= data['rate'] * left.T @ gradient
        left -= data['rate'] * left_grad

    def errors(weights):
        prediction = (features[300:] @ weights).argmax(axis=1)
        return int((prediction != labels[300:].argmax(axis=1)).sum())

    return dict(summary=f'{left.size+right.size} trainable parameters',
                metrics={'Before':errors(base),'After':errors(base+left@right)},
                details=dict(validation_rows=100, frozen_parameters=base.size,rank=rank))
