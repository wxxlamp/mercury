# 片中术语候选

定义为对影片画面及用法的转述。时间码对应[本地原片](../../../../reference/奶茶店讲透进程与线程/原片/BV1y8sA62Ehm.mp4)。下面保留技术道具的识别方式，供读者理解为何转场有效。后续跨题材创作可重新选择道具。

```yaml
- {id: g01, type: term, term: 进程, source_chapter: "01:15–01:54", author_definition: "程序文件被启动一次，运行中的那份程序有编号、资源和自己的窗口。", key_distinction: "同一文件可启动多份，九扇窗对应九份运行实例。", why_it_matters: "从静止文件到一扇窗、再到九扇窗，观众能辨认系统层级。", tags: [容器, 道具]}
- {id: g02, type: term, term: 阻塞, source_chapter: "02:46–03:38", author_definition: "执行指针停在等进度的步骤，等候期间仍占着接活的位置。", key_distinction: "等待会占住服务位置；CPU 表仍可很低。", why_it_matters: "要同时画出被占的位置、队伍里的新任务、空闲的运算能力。", tags: [停顿, 症状]}
- {id: g03, type: term, term: 线程, source_chapter: "06:07–07:52", author_definition: "一份进程中可以有多个执行者，各自记住执行到了哪里，能接触同一份进程内数据。", key_distinction: "片中指针的个人进度和窗内共享数据分别落在两处。", why_it_matters: "一个等待的箭头和另一个仍前进的箭头足以解释第一次改动。", tags: [角色, 共享资源]}
- {id: g04, type: term, term: 并发与并行, source_chapter: "08:08–08:54", author_definition: "一段时间里多个工作都有进展；同一时刻可有多个核各做一件事。", key_distinction: "时间段与同一时刻这两种观察口径分别画出。", why_it_matters: "四把椅子固定，换时间窗口即可让观众看见区别。", tags: [时间, 对照]}
- {id: g05, type: term, term: 上下文切换, source_chapter: "09:15–10:15", author_definition: "换人使用 CPU 时需保留当前执行状态并接上另一人的状态，还可能带来缓存成本。", key_distinction: "片中换座位相当于切换执行者；等待中的任务另放在一边。", why_it_matters: "同一组椅子可承接调度与成本，减少新符号。", tags: [调度, 代价]}
- {id: g06, type: term, term: 竞态条件, source_chapter: "10:50–11:42", author_definition: "两人修改同一数值时，读出、计算、写回的先后次序会改变最后的值。", key_distinction: "先展示一进一出预期抵消，再展开同一个细小步骤。", why_it_matters: "把异常大数缩成两位角色的一次交错，观众能亲自推结果。", tags: [冲突, 微观回放]}
- {id: g07, type: term, term: 锁与死锁, source_chapter: "12:24–13:09", author_definition: "给同一临界操作设一次一人的通行；两人各持不同锁并等对方的锁时，进度会停止。", key_distinction: "锁保护哪份数据、谁能拿到它要画清；各个进程的本地数字另需汇总。", why_it_matters: "一把锁和两把锁分别承担解决冲突、暴露相互等待两种任务。", tags: [互斥, 边界]}
- {id: g08, type: term, term: 线程池, source_chapter: "13:57–16:12", author_definition: "有限数量的执行位置反复接活，忙满后请求排队或按策略处理。", key_distinction: "长等的业务和短小的下单共用位置，会改变排队结果。", why_it_matters: "同一时间轴让观众看到耗时很短的业务为何也等很久。", tags: [队列, 容量]}
- {id: g09, type: term, term: 协程, source_chapter: "17:19–17:45，23:05–23:32", author_definition: "同一线程内多个可暂停、可恢复的任务各记住自己的进度，等待时把执行机会让出来。", key_distinction: "保留了卡片和编号，只有一支执行指针；一次阻塞调用会影响同线程的其余卡片。", why_it_matters: "订单卡保留身份，使挂起、恢复和失效边界都能看见。", tags: [挂起, 恢复]}
- {id: g10, type: term, term: I/O 多路复用, source_chapter: "19:18–20:24", author_definition: "一个线程等许多连接的事件，借助系统得知哪些连接已经就绪。", key_distinction: "select、poll、epoll 在片中按提交名单、扫描和就绪通知的方式比较；测试限定连接总数与就绪数。", why_it_matters: "一次只有一条消息，才看得出逐个查找与拿到就绪项的工作量差异。", tags: [连接, 通知]}
- {id: g11, type: term, term: GIL, source_chapter: "24:07–24:57", author_definition: "片中采用带 GIL 的 Python 运行条件，同一解释器执行 Python 代码要竞争这把锁。", key_distinction: "先前保护业务计数的锁与这里的解释器锁承担不同任务；运行环境需交代。", why_it_matters: "同一组椅子、同进程一把锁和多进程各一把锁可以连续比较。", tags: [运行时, 边界]}
- {id: g12, type: term, term: 正式叫法, source_chapter: "05:25、07:52、10:15、17:08、22:34、25:35", author_definition: "已在业务里演过的角色、动作和区别，随后汇到黄条表头的术语页。", key_distinction: "前面的故事提供记忆指向，术语页承担命名和回看。", why_it_matters: "制作时能检查每个定义是否有一道观众刚看见的动作对应。", tags: [形式, 命名]}
```
