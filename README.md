# 过载擂台 · OVERTURN

WindpostCanvas 为 BA-023/270 制作的双机器人擂台动画。白橙色的 FLINT 与青蓝色的 ARGON 从圆台两侧接近，双手抵住对方争夺中心。第一次脱开后，ARGON 反向逼近。FLINT 在边线处稳住，弯膝降低重心，借双臂上挑推开对手。ARGON 双脚离地，向后翻倒在地。最后只有 FLINT 站立，举臂示意。

先看 07_output/OVERTURN.mp4。片长 30 秒，1280 × 720，24 fps，720 帧，画面叙事，无声。08_preview 每镜有首中尾联系表、单镜小样和中帧对照图。顺序见 shotlist.csv。文件名使用全片帧号，每镜 60 帧。

## 源文件与编辑

1. 用 Blender 4.5.18 LTS 打开 01_project/OVERTURN.blend。建议保持禁用自动执行。源工程只用内置功能，无需网络。单位为米，比例 1。一个场景、一条时间轴。可先切相机视图，按空格播放。想看场景颜色分级，请切到渲染预览。材质使用 Shader to RGB，渲染器选 EEVEE。
2. 展开 01 CHAR，姿态模式选择 RIG_FLINT 或 RIG_ARGON。各有 15 根骨骼。hips 带动腿与 spine，spine 带动头部和双臂。旋转上臂、前臂或握把后，相连的装甲会跟随。物体模式可调整扣爪 JAW_FLINT.L、JAW_ARGON.R 等的开度和位置。两只手各自有握持节点，改一边时请同时校正对侧。
3. 02 至 04 集合为擂台入口、地面、内圈和观众席。05 MOTION 中有 10 组碰撞闪光与火星，最后一组另含三道扩散光圈 WAVE_0、WAVE_1、WAVE_2。节奏按接触点和最后落地时间编排。若改动作时机，需同步移动这些效果的关键帧。07 SHOTS 在 1、61、121 帧起每隔 60 帧切到下一台相机，最后一机起自 661 帧。
4. 从第 113 帧看第一次单侧接触，到第 140 帧两对手均相抵。第 310 帧双方已脱开。第 353、370 帧再次先后锁住。第 513 帧白橙方下沉，第 548 帧最后一对手仍接触，随后青蓝方失衡，至第 591 帧背部落地。第 630 至 720 帧青蓝方保持倒地。
5. F12 渲染当前帧，与 08_preview 同机位的 match 图比对。设置为 EEVEE 8 采样、Standard、RGB 16 位 PNG。默认输出 //../04_render/SH01/####。若用界面批渲，请先按分镜区间指定对应的 SHxx 输出目录。手工试改或重渲建议在副本中进行。

## 可选复查与重建

从项目根目录执行。只验证源工程时可以省去最后两个参数。验证工具只读，另有六组在内存中改坏数据的反例，执行后不保存。

```
blender -b --factory-startup --disable-autoexec 01_project/OVERTURN.blend --python-exit-code 13 --python 01_project/verify.py -- images
```

成功应显示 12 行 PASS 和 VERIFIED OVERTURN。核验包括 12 次运镜、双方视线、手部锁扣、两段对抗、倒地及冲击波。逐帧检查手掌前缘参考点和带角色名前缀的基础网格顶点。手部参考点在 grip.L 或 grip.R 前方 96 毫米。模型检查不覆盖所有运动中的三角面。关节、手套和插接件保留设计上的交叠。

将 images 换为 test-short、test-format、test-cut、test-fx、test-hit、test-fall，分别模拟截短时间轴、降低位深、移除切镜、停掉一个光圈、移开一只手、改变落地后的头部位置。应在 01、02、04、06、07、08 项中止并返回 13。

按帧自动分目录重渲并从原帧编码。下列操作会覆盖副本中的帧与成片。最后一步需要 Python 3 和 FFmpeg 7.1 含 libx264。源工程预览与渲染均不需要这两个工具。

```
blender -b --factory-startup --disable-autoexec 01_project/OVERTURN.blend --python-exit-code 13 --python 01_project/render.py -- 1 720
python 05_edit/encode.py ffmpeg
```

实际执行记录见 CHECKS.txt。不同设备的阴影和边缘采样可能略有差别。原始文件按 SHA256SUMS.txt 核对。使用范围及文件对应关系见 RIGHTS.md、manifest.json 与合同附件清单。
