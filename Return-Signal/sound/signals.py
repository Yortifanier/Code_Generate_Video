"""Fictional civilian radio traffic, timed in seconds from the opening frame."""
# start, relay ID, eSpeak language + voice, rate, pitch, speech and translation
DISPATCHES = [
    (6.7, "布宜诺斯艾利斯", "es+m2", 139, 42, [
        ("Aquí Buenos Aires. ¿Nos reciben?", "这里是布宜诺斯艾利斯。能听见我们吗？"),
        ("Van a oír tres notas.", "你们会听见三个音。"),
        ("Así llamaba yo a mi hija para cenar.", "从前我就是这样叫女儿回家吃饭的。"),
    ]),
    (27.1, "汉堡", "de+f3", 142, 48, [
        ("Das Messgerät zeigt immer wieder null.", "仪器读数一直是零。"),
        ("Wir haben es an einem Diamanten geprüft.", "我们用一颗钻石校验过仪器。"),
        ("Dort erkennt es jede Unebenheit.", "钻石上再小的起伏，它都测得出来。"),
    ]),
    (46.3, "曼彻斯特", "en+m3", 137, 48, [
        ("We tried a shorter wavelength.", "我们换了更短的波长。"),
        ("Still no scattered light from the drop.", "水滴依然没有散射光。"),
        ("Even at this scale, it's a perfect mirror.", "在这个尺度上，它仍是一面完美的镜子。"),
    ]),
    (65.5, "图卢兹", "fr+f4", 144, 43, [
        ("On devrait voir vibrer les atomes.", "按理说，我们应该能看见原子的振动。"),
        ("Mais à la surface, rien ne bouge.", "可它的表面没有任何动静。"),
        ("Même du côté du soleil.", "连向阳的那一面也一样。"),
    ]),
    (84.6, "都灵", "it+m1", 144, 44, [
        ("Pensate alla forza che tiene insieme i nuclei.", "想想把原子核束缚在一起的那种力。"),
        ("E se tenesse insieme tutta la goccia?", "如果它束缚住了整颗水滴呢？"),
    ]),
    (102.2, "喀山", "ru+f2", 137, 46, [
        ("Мы видим след от удара пылинки.", "我们看见了一粒尘埃碰撞的痕迹。"),
        ("Пыль превратилась в пар.", "尘埃已经汽化了。"),
        ("А на капле нет ни одной царапины.", "水滴上却没有一道划痕。"),
    ]),
    (120.1, "开普敦", "en+f1", 142, 42, [
        ("The ship's choir has been up since four.", "舰上的合唱团凌晨四点就起床了。"),
        ("They want the first thing our visitors hear", "他们希望客人最先听见的"),
        ("to be a human voice.", "是人的声音。"),
    ]),
    (138.2, "累西腓", "pt-br+m3", 140, 46, [
        ("A cidade inteira apagou as luzes.", "整座城市都熄了灯。"),
        ("Só a ponte ficou acesa.", "只留下桥上的灯火。"),
        ("É o nosso jeito de dizer bem-vindos.", "我们用这样的方式，向他们说一声欢迎。"),
    ]),
    (158.7, "里昂", "fr+f2", 143, 50, [
        ("À l'école, chaque enfant a dessiné sa maison.", "学校里的每个孩子都画了自己的家。"),
        ("On a envoyé les dessins ce matin.", "今天早上，我们把画发了出去。"),
        ("Ils sauront où nous trouver.", "这样，他们就知道去哪儿找我们了。"),
    ]),
    (178.6, "珀斯", "en-us+m1", 138, 47, [
        ("Wait. I'm getting a second formation.", "等等，我看见了另一支编队。"),
        ("Every light comes on at the same time as ours.", "他们的灯和我们的灯同时亮起。"),
        ("That's us in the silver.", "那片银光里，是我们自己。"),
    ]),
    (199.5, "波恩", "de+m3", 143, 45, [
        ("Was für ein schönes Geschenk.", "多美的一份礼物啊。"),
        ("Zum ersten Mal sehen wir uns alle zusammen.", "我们第一次看见所有人站在一起。"),
        ("So, wie sie uns sehen.", "就像他们眼里的我们。"),
    ]),
    (220.1, "巴勒莫", "it+f1", 136, 47, [
        ("In porto le navi suonano tutte insieme.", "在港口，船只会一起鸣笛。"),
        ("Quassù accendiamo le luci.", "到了这里，我们就亮起灯。"),
        ("Guardate come brillano.", "你看，它们多亮啊。"),
    ]),
    (238.0, "布宜诺斯艾利斯", "es+m2", 139, 42, [
        ("Aquí Buenos Aires. La misma señal.", "这里是布宜诺斯艾利斯。还是那个信号。"),
        ("Tres notas. ¿Se acuerdan?", "三个音。还记得吗？"),
    ]),
    (249.7, "布宜诺斯艾利斯", "es+m2", 136, 42, [
        ("Creo que nos contestan.", "我想，他们在回信了。"),
    ]),
    (304.4, "布宜诺斯艾利斯", "es+m2", 129, 42, [
        ("¿Nos reciben?", "能听见我们吗？"),
    ]),
]
