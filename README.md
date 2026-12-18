# 塞尔达桌宠定妆图

这组 12 位角色的静态定妆图参考了《织梦岛》重制版的玩具造型。点击下方总览可查看大图，根目录里有按相同编号排列的 1152 × 1152 白底无字 PNG 单图。

[![12 位角色的定妆图总览](preview/Zelda-12-figures.png)](preview/Zelda-12-figures.png)

## 萨莉亚 · 陶笛版桌宠

这套 3D Q 版桌宠以[萨莉亚立绘](塞尔达传说-3D角色收藏图鉴/07-萨莉亚-Saria-NS2重制版-立绘参考版.png)为原型。她会眨眼、挥手、跳跃，专注时会捧起陶笛闭眼吹奏。

[![萨莉亚的 9 组动作和 16 个视线方向](pets/saria-ocarina/previews/all-states.gif)](pets/saria-ocarina/previews/all-states.mp4)

- [PNG 动画图集](pets/saria-ocarina/final/spritesheet-extended.png)和[无损 WebP 图集](pets/saria-ocarina/final/spritesheet.webp)均为 v2 格式，尺寸为 1536 × 2288，每格 192 × 208 像素。
- [逐帧总览](pets/saria-ocarina/previews/contact-extended.png) · [转头动图](pets/saria-ocarina/previews/look-loop.gif) · [全部预览](pets/saria-ocarina/previews)
- [原始动作图条](pets/saria-ocarina/decoded) · [57 张动作帧](pets/saria-ocarina/frames) · [参考图](pets/saria-ocarina/references) · [制作提示词模板](pets/saria-ocarina/prompts) · [检查报告](pets/saria-ocarina/qa)

另见[12 位角色的 3D 手办风格立绘与合集](塞尔达传说-3D角色收藏图鉴)。

## 重新渲染

[source](source) 目录中保存了 Blender 建模和渲染脚本。使用 Blender 4.3.2，在仓库根目录运行以下命令即可重绘 06 玛隆和 07 萨莉娅。

```powershell
blender --background --factory-startup -noaudio --python-exit-code 1 --python ./source/run.py -- 1152 22 6 7
```

`--` 后依次填写图片边长、采样数和角色编号。新图会写入 `source` 目录，根目录里的原图会保留。
