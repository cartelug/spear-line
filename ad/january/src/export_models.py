"""python export_models.py <models-dir>   Turns the official Real-ESRGAN weights (.pth) into ONNX files the graphics card can run.
Run once. Needs torch and onnx. Weights: github.com/xinntao/Real-ESRGAN releases v0.2.1 (x2plus) and v0.2.5.0 (general-x4v3)."""
import sys, torch, torch.nn as nn, torch.nn.functional as F
D = sys.argv[1]; T = 256

class RDB(nn.Module):
    def __init__(s, f=64, g=32):
        super().__init__()
        for i in range(5): setattr(s, f'conv{i+1}', nn.Conv2d(f + i*g, g if i < 4 else f, 3, 1, 1))
    def forward(s, x):
        fs = [x]
        for i in range(4): fs.append(F.leaky_relu(getattr(s, f'conv{i+1}')(torch.cat(fs, 1)), 0.2))
        return s.conv5(torch.cat(fs, 1)) * 0.2 + x
class RRDB(nn.Module):
    def __init__(s): super().__init__(); s.rdb1, s.rdb2, s.rdb3 = RDB(), RDB(), RDB()
    def forward(s, x): return s.rdb3(s.rdb2(s.rdb1(x))) * 0.2 + x
class X2Plus(nn.Module):
    def __init__(s):
        super().__init__(); c = lambda i, o: nn.Conv2d(i, o, 3, 1, 1)
        s.conv_first = c(12, 64); s.body = nn.Sequential(*[RRDB() for _ in range(23)]); s.conv_body = c(64, 64)
        s.conv_up1, s.conv_up2, s.conv_hr, s.conv_last = c(64, 64), c(64, 64), c(64, 64), c(64, 3)
    def forward(s, x):
        f = s.conv_first(F.pixel_unshuffle(x, 2)); f = f + s.conv_body(s.body(f)); a = lambda v: F.leaky_relu(v, 0.2)
        f = a(s.conv_up1(F.interpolate(f, scale_factor=2, mode='nearest'))); f = a(s.conv_up2(F.interpolate(f, scale_factor=2, mode='nearest')))
        return s.conv_last(a(s.conv_hr(f)))
class X4V3(nn.Module):
    def __init__(s):
        super().__init__(); L = [nn.Conv2d(3, 64, 3, 1, 1), nn.PReLU(64)]
        for _ in range(32): L += [nn.Conv2d(64, 64, 3, 1, 1), nn.PReLU(64)]
        s.body = nn.ModuleList(L + [nn.Conv2d(64, 48, 3, 1, 1)])
    def forward(s, x):
        y = x
        for m in s.body: y = m(y)
        return F.pixel_shuffle(y, 4) + F.interpolate(x, scale_factor=4, mode='nearest')

for net, src, out in ((X2Plus(), 'RealESRGAN_x2plus.pth', 'esrgan-x2plus.onnx'), (X4V3(), 'realesr-general-x4v3.pth', 'esrgan-x4v3.onnx')):
    w = torch.load(f'{D}/{src}', map_location='cpu', weights_only=True); w = w.get('params_ema', w.get('params', w))
    net.load_state_dict(w, strict=True); net.eval()
    with torch.no_grad(): torch.onnx.export(net, torch.zeros(1, 3, T, T), f'{D}/{out}', input_names=['x'], output_names=['y'], opset_version=17, dynamo=False)
    print('wrote', out)
