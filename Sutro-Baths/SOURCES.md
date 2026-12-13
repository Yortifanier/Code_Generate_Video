# 萨特罗浴场｜复原依据与取舍

复原以旧金山萨特罗浴场 **1896 年春对公众开放游泳前后** 的样貌为目标。最接近这个时间的室内影像包括 Taber 于 [1896 年 4 月 23 日拍摄的参观团照片](https://www.cliffhouseproject.com/environs/sutrobaths/interior/363813419791%2050pct.jpg)和 Pacific Illustrating Bureau 的 [5 月 1 日玻璃幻灯片](https://www.cliffhouseproject.com/environs/sutrobaths/interior/325599595082.jpg)。两者在 [Cliff House Project 室内影像目录](https://www.cliffhouseproject.com/environs/sutrobaths/interior/interior.htm)中分别编号 17 和 11。

据[美国国家公园管理局的浴场简史](https://www.nps.gov/goga/learn/historyculture/sutro-baths.htm)，早期玻璃大厅内设七座泳池、滑道、跳板和看台。溜冰场属于后期改建。开发商于 1964 年购下浴场并开始拆除，1966 年的火灾烧毁了当时尚存的建筑，今天海边仍可见混凝土遗迹。

## 如何读图

[Cliff House Project 图纸目录](https://www.cliffhouseproject.com/environs/sutrobaths/blueprints/blueprints.htm)收录了 2007 年在旧金山公共图书馆拍摄的部分蓝图。整理者查阅了五卷中的三卷，图纸跨越不同年代，也含未按图实施的方案。下表的图号沿用网站照片文件名，方便回查原图。

| 建筑部位 | 图纸或照片 | 可辨认的细节 |
| --- | --- | --- |
| 泳池平面 | [图 062–065，增建溜冰场前](https://www.cliffhouseproject.com/environs/sutrobaths/blueprints/pic%20062-065.jpg)及[图 067，主楼梯基础](https://www.cliffhouseproject.com/environs/sutrobaths/blueprints/pic%20067.jpg) | 西侧临海长池与内侧并列的五座较短泳池方向垂直。第七座淡水小池在主楼梯下端，位置独立。 |
| 屋架与看台 | [图 033，屋顶剖面](https://www.cliffhouseproject.com/environs/sutrobaths/blueprints/pic%20033.jpg)及 [Taber 第 6860 号南向照片，约 1894 年](https://www.cliffhouseproject.com/environs/sutrobaths/interior/Sutro%20Baths%20Taber%206860.jpg) | 三跨浅拱桁架由细柱支撑，临海两跨近等高，靠山一跨在阶梯看台上方抬高。各跨屋脊有狭长的双坡气楼。 |
| 海岸一侧的轮廓 | [从 Point Lobos 回望浴场，约 1896 年，wnp15.280](https://www.cliffhouseproject.com/environs/sutrobaths/1896c%20Sutro%20Baths%20from%20Pt%20Lobos%20wnp15.280.jpg) | 可对照屋脊的高低变化、坡上入口建筑与北端高烟囱的相对位置。 |

## 尺度与色彩的可信范围

J. E. Van Hoosear 在 1912 年 9 月的文章 [*“Pacific Service” Supplies the World’s Largest Baths*](https://www.sfmuseum.org/hist2/baths.html) 中记载，浴场长 499.5 英尺、宽 254.1 英尺，设六座海水池和一座淡水池。换算后的 **约 152 × 77 米** 是整座浴场的尺度，单独的泳池大厅只占其中一部分。

这份记录比目标年代晚约十六年。文中提到墙面和构架漆成绿色，只能为早期配色提供线索。柱距、屋架高度、栏杆和滑道曲线依图纸与照片比例近似重建。玻璃反光、水色、日照和声景属于影片创作，无法从这些资料确定某一天的实际状况。

## 片中如何使用这些资料

- **图 033 的三跨屋顶**对应 [vaults.py](vaults.py)。模型将三跨都取为 24 米，从海侧起前两跨檐高为 11.5 米，看台一跨为 17.2 米。拱顶再升约 4.4 米，顶部有双坡气楼。按图纸可辨认的柱网与照片比例，大厅沿南北取 14 个 7.62 米的开间，全长约 106.7 米。南北附属体量和堤岸将模型的纵向范围延伸至约 152 米。
- **入口楼梯**参考 [W. C. Billington 拍摄的前厅东向照片](https://www.cliffhouseproject.com/environs/sutrobaths/interior/Sutro%20Baths%20stairs%20by%20Billington.jpg)。[gallery.py](gallery.py) 用四段共 64 级踏步、两侧植物台和木质窗墙重现视线。为保留楼梯中轴的开敞感，在靠池一端以横梁和两侧立柱支承该跨。具体段数、柱位和构造做法均为模型假设。
- **泳池和娱乐设施**对应 [plunge.py](plunge.py)。从海边数，1 号为长池，2 至 6 号为横向短池。单列的 7 号是本图对淡水池的编号。7 条滑道、30 只吊环取自 1912 年清单，其在 1896 年的位置和数量未能逐一确认。看台和更衣室只表现空间关系，未逐座复原。泳池水面使用统一标高，剖面示意的水深不代表史实。
- **远景**参考约 1896 年的 wnp15.280。克利夫屋、玻璃屋面、气楼、附楼和烟囱由 [coast.py](coast.py) 与 [envelope.py](envelope.py) 生成。崖岸和平面外轮廓使用简化地形。锅炉设备、取水隧道和博物馆藏品没有纳入模型。
- **片尾**以原建筑占地和部分池边界推演出残墙与碎石，保留相同的海岸视角，见 [ruins.py](ruins.py)。它表现与完整建筑的空间对照，不能据此判断某一年遗址的具体损毁位置。

历史影像用于比对尺度和外形。仓库中没有复制这些图像或将它们投射到模型表面。下图由 [plate.py](plate.py) 按程序设定重新绘制。

![模型平面与剖面](plate.png)
