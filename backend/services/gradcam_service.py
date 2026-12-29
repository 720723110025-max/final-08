import cv2
import numpy as np
import torch


class GradCAM:
    def __init__(self, model):
        self.model = model
        self.activations = None
        self.gradients = None
        target = model.backbone.layer4[-1].conv2
        target.register_forward_hook(self._forward_hook)
        target.register_full_backward_hook(self._backward_hook)

    def _forward_hook(self, _module, _inputs, output):
        self.activations = output.detach()

    def _backward_hook(self, _module, _grad_input, grad_output):
        self.gradients = grad_output[0].detach()

    def generate(self, tensor, original_bgr, output_path):
        self.model.zero_grad()
        logits = self.model(tensor)
        index = logits.argmax(dim=1).item()
        logits[0, index].backward()
        weights = self.gradients.mean(dim=(2, 3), keepdim=True)
        cam = (weights * self.activations).sum(dim=1).squeeze()
        cam = torch.relu(cam).cpu().numpy()
        cam -= cam.min()
        if cam.max() > 0:
            cam /= cam.max()
        cam = cv2.resize(cam, (original_bgr.shape[1], original_bgr.shape[0]))
        heatmap = cv2.applyColorMap(np.uint8(255 * cam), cv2.COLORMAP_JET)
        overlay = cv2.addWeighted(original_bgr, 0.55, heatmap, 0.45, 0)
        cv2.imwrite(output_path, overlay)
        return output_path
