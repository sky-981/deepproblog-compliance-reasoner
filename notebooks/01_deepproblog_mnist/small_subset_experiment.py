from pathlib import Path

import torch

from deepproblog.dataset import DataLoader
from deepproblog.engines import ExactEngine
from deepproblog.evaluate import get_confusion_matrix
from deepproblog.examples.MNIST.data import MNIST_train, MNIST_test, addition
from deepproblog.examples.MNIST.network import MNIST_Net
from deepproblog.model import Model
from deepproblog.network import Network
from deepproblog.train import train_model

torch.manual_seed(0)

train_set = addition(1, "train")
test_set = addition(1, "test")

# only 200 of the ~30000 training pairs, to see how accuracy drops with much less data
train_set.data = train_set.data[:200]
# keep the first learning run short enough for a CPU-only laptop
test_set.data = test_set.data[:200]

network = MNIST_Net()
net = Network(network, "mnist_net", batching=True)
net.optimizer = torch.optim.Adam(network.parameters(), lr=1e-3)

model_path = Path(__file__).parent / "models" / "addition.pl"
model = Model(str(model_path), [net])
model.set_engine(ExactEngine(model), cache=True)
model.add_tensor_source("train", MNIST_train)
model.add_tensor_source("test", MNIST_test)

loader = DataLoader(train_set, 2, False)
train_model(model, loader, 1, log_iter=50)

print("Accuracy:", get_confusion_matrix(model, test_set).accuracy())
