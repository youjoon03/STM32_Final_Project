import numpy as np
import matplotlib.pyplot as plt
class Momentum:
    def __init__(self, lr=0.01, momentum=0.9):
        self.lr = lr
        self.momentum = momentum 
        self.v = None 

    def update(self, params, grads):
        if self.v is None:
            self.v = {}
            for key, val in params.items():
                self.v[key] = np.zeros_like(val)
        for key in params.keys():
            self.v[key] = self.momentum * self.v[key] - self.lr * grads[key]
            params[key] += self.v[key]

def f(x, y):
    return x**2 / 20.0 + y**2
def df(x, y):
    return x / 10.0, 2.0 * y

params = {'x': -7.0, 'y': 2.0}
grads = {'x': 0.0, 'y': 0.0}
optimizer = Momentum(lr=0.1)
x_history, y_history = [], []
for i in range(30):
    x_history.append(params['x'])
    y_history.append(params['y'])
    grads['x'], grads['y'] = df(params['x'], params['y'])
    optimizer.update(params, grads)
print('Momentum 최종 위치: x=%.4f, y=%.4f, f=%.6f' % (params['x'],
params['y'], f(params['x'], params['y'])))

X, Y = np.meshgrid(np.arange(-10, 10, 0.01), np.arange(-5, 5, 0.01))
Z = f(X, Y)
Z[Z > 7] = 0
plt.plot(x_history, y_history, 'o-', color='red')
plt.contour(X, Y, Z)
plt.plot(0, 0, '+', markersize=15)
plt.xlim(-10,10)
plt.ylim(-10, 10)
plt.title('Momentum')
plt.xlabel('x')
plt.ylabel('y')
plt.show()