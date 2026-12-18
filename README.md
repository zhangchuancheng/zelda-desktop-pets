# 塞尔达桌宠定妆图

这组 12 位角色的静态定妆图参考了《织梦岛》重制版的玩具造型。点击下方总览可查看大图，根目录里有按相同编号排列的 1152 × 1152 白底无字 PNG 单图。

[![12 位角色的定妆图总览](preview/Zelda-12-figures.png)](preview/Zelda-12-figures.png)

## 重新渲染

[source](source) 目录中保存了 Blender 建模和渲染脚本。使用 Blender 4.3.2，在仓库根目录运行以下命令即可重绘 06 玛隆和 07 萨莉娅。

```powershell
blender --background --factory-startup -noaudio --python-exit-code 1 --python ./source/run.py -- 1152 22 6 7
```

`--` 后依次填写图片边长、采样数和角色编号。新图会写入 `source` 目录，根目录里的原图会保留。
