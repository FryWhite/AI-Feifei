## 🤖 Assistant

以下为您提供从零开始制作桌面AI宠物挂件的完整操作指南，每一步都清晰可执行。

---

# 桌面AI像素宠物挂件开发与打包全流程

## 第一步：制作像素小人动画

1. **选择绘图软件**  
   推荐使用 **Aseprite**（收费，像素画专用）或 **Piskel**（免费在线版：piskelapp.com）。本文以Piskel为例。

2. **创建角色动作文件**  
   为你的像素角色设计三个动作：待机、被点击、说话。每个动作包含多帧（如4-8帧）以形成简单动画。

   - `idle`：呼吸/眨眼等细微动作。
   - `click`：被戳时微跳或晃动。
   - `talk`：嘴巴张合或身体起伏。

3. **绘制帧并导出**  
   在Piskel中：
   - 新建画布，尺寸建议 **48×48** 或 **64×64** 像素。
   - 为每个动作新建一个文件（或图层），逐帧绘制。
   - 导出时选择 **PNG序列**，勾选“透明背景”。
   - 导出后你将得到一系列命名如 `frame_001.png` 的文件。

4. **重命名并归类**  
   将导出的帧文件放入以下文件夹结构，并按规范重命名：
   ```
   你的项目文件夹/resources/actions/
       ├── idle/
       │   ├── idle_0.png
       │   ├── idle_1.png
       │   ├── idle_2.png
       │   └── idle_3.png
       ├── click/
       │   ├── click_0.png
       │   ├── click_1.png
       │   └── click_2.png
       └── talk/
           ├── talk_0.png
           ├── talk_1.png
           ├── talk_2.png
           └── talk_3.png
   ```
   **帧命名规则**：`动作名_序号.png`，序号从0开始连续递增。

---

## 第二步：准备开发环境

1. **安装 Python 3.9 或更高版本**  
   从 python.org 下载，安装时勾选“Add Python to PATH”。

2. **创建项目文件夹**  
   在桌面新建文件夹，命名为 `AIPet`。

3. **安装依赖库**  
   打开命令提示符（cmd）并执行：
   ```bash
   pip install pygame openai pyinstaller
   ```

4. **将资源放入项目**  
   把上一步准备好的 `resources` 文件夹整个复制到 `AIPet` 目录下。

---

## 第三步：编写配置文件

在 `AIPet` 文件夹内新建 `config.ini`，内容如下（请替换你的 API 信息）：

```ini
[API]
key = sk-your-api-key-here
base_url = https://api.openai.com/v1
model = gpt-4o-mini

[Character]
name = 小宠物
system_prompt = 你是一只可爱的像素宠物，说话简短活泼，使用颜文字，每次回复不超过两句话。
```

---

## 第四步：编写程序代码

下面给出核心代码，你可以直接复制使用。**注意代码中已处理打包后的资源路径问题。**

### 1. `src/animation.py` - 动画加载与播放
```python
import pygame
import os

class Animation:
    def __init__(self, frame_paths, frame_duration=0.15):
        self.frames = [pygame.image.load(p) for p in frame_paths]
        self.frame_duration = frame_duration
        self.current_time = 0
        self.current_frame = 0
        self.done = False

    def update(self, dt):
        self.current_time += dt
        if self.current_time >= self.frame_duration:
            self.current_time = 0
            self.current_frame += 1
            if self.current_frame >= len(self.frames):
                self.current_frame = 0
                self.done = True

    def get_current_frame(self):
        return self.frames[self.current_frame]

    def reset(self):
        self.current_frame = 0
        self.current_time = 0
        self.done = False
```

### 2. `src/ai_client.py` - AI对话
```python
from openai import OpenAI

class AIClient:
    def __init__(self, api_key, base_url, model):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

    def chat(self, system_prompt, user_msg):
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_msg}
            ],
            max_tokens=100,
            temperature=0.9
        )
        return resp.choices[0].message.content
```

### 3. `src/pet_engine.py` - 主逻辑
```python
import pygame
import sys
import os
from src.animation import Animation

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class PetEngine:
    def __init__(self, config):
        pygame.init()
        self.config = config
        self.width, self.height = 64, 64
        self.screen = pygame.display.set_mode((self.width, self.height),
                                              pygame.HWSURFACE | pygame.SRCALPHA | pygame.NOFRAME)
        pygame.display.set_caption("Pet")
        self.clock = pygame.time.Clock()
        self.running = True

        # 加载动画
        self.animations = {
            "idle": Animation(self._load_frames("idle"), 0.2),
            "click": Animation(self._load_frames("click"), 0.1),
            "talk": Animation(self._load_frames("talk"), 0.15)
        }
        self.current_state = "idle"
        self.current_anim = self.animations["idle"]
        self.pet_pos = [100, 100]

        # AI clients
        from src.ai_client import AIClient
        self.ai = AIClient(config["API"]["key"], config["API"]["base_url"], config["API"]["model"])
        self.system_prompt = config["Character"]["system_prompt"]

        # 对话相关
        self.reply_text = ""
        self.showing_text = ""
        self.text_index = 0
        self.text_timer = 0

    def _load_frames(self, action_name):
        folder = resource_path(f"resources/actions/{action_name}")
        frames = []
        i = 0
        while True:
            path = os.path.join(folder, f"{action_name}_{i}.png")
            if not os.path.exists(path):
                break
            frames.append(path)
            i += 1
        return frames

    def run(self):
        while self.running:
            dt = self.clock.tick(30) / 1000.0
            self._handle_events()
            self._update(dt)
            self._draw()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                # 点击宠物
                self._change_state("click")
                # 弹出简单输入框获取用户提问
                self._ask_user()

    def _ask_user(self):
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        user_input = tk.simpledialog.askstring("对话", "你想对小宠物说什么？")
        if user_input and user_input.strip():
            self._change_state("talk")
            try:
                reply = self.ai.chat(self.system_prompt, user_input)
                self.start_text_sequence(reply)
            except Exception as e:
                self.start_text_sequence("(呜...我的网络卡了T_T)")

    def start_text_sequence(self, text):
        self.reply_text = text
        self.text_index = 0
        self.showing_text = ""
        self.text_timer = 0

    def _change_state(self, state):
        self.current_state = state
        self.current_anim = self.animations[state]
        self.current_anim.reset()

    def _update(self, dt):
        if self.current_state == "talk" and self.reply_text:
            self.text_timer += dt
            if self.text_timer >= 0.1 and self.text_index < len(self.reply_text):
                self.showing_text += self.reply_text[self.text_index]
                self.text_index += 1
                self.text_timer = 0
            if self.text_index >= len(self.reply_text):
                self.reply_text = ""
                self._change_state("idle")

        self.current_anim.update(dt)

    def _draw(self):
        self.screen.fill((0, 0, 0, 0))  # 透明背景
        frame = self.current_anim.get_current_frame()
        self.screen.blit(frame, (0, 0))

        # 绘制对话气泡
        if self.showing_text:
            font = pygame.font.SysFont("simhei", 14)
            text_surface = font.render(self.showing_text, True, (0, 0, 0), (255, 255, 255))
            self.screen.blit(text_surface, (0, -30))

        pygame.display.update()
```

### 4. `main.py` - 入口文件
```python
import configparser
import os
import sys
from src.pet_engine import PetEngine

if __name__ == "__main__":
    # 读取配置文件
    config_path = os.path.join(os.path.dirname(sys.executable), 'config.ini')
    if not os.path.exists(config_path):
        config_path = 'config.ini'   # 开发模式
    conf = configparser.ConfigParser()
    conf.read(config_path, encoding='utf-8')

    engine = PetEngine(conf)
    engine.run()
```

---

## 第五步：本地测试运行

1. 打开命令提示符，进入 `AIPet` 目录。
2. 执行命令：
   ```bash
   python main.py
   ```
3. 如果一切正常，你会在桌面左上角看到一个透明背景的宠物，点击它会弹出输入框，输入内容后宠物会显示回复气泡并播放说话动画。  
   若报错，检查 `config.ini` 中的 API 信息，以及 `resources` 目录是否正确。

---

## 第六步：打包为 EXE

1. 在 `AIPet` 目录下打开命令提示符，运行打包命令：
   ```bash
   pyinstaller --onefile --windowed --add-data "resources/actions;resources/actions" --name MyAIPet main.py
   ```
   - 如果你的系统是 Linux 或 macOS，分号 `;` 需改为冒号 `:`。
   - 确保 `--add-data` 参数正确，将 `resources/actions` 打包进 EXE。

2. 打包成功后，会在 `dist` 文件夹内生成 `MyAIPet.exe`。

3. **将 `config.ini` 复制到 `dist` 文件夹**，与 EXE 放在一起。

4. **双击 `MyAIPet.exe` 测试**：应该看到一个独立的宠物窗口，功能与开发时完全一致。

---

## 第七步：交付给他人

1. 新建一个文件夹 `MyAIPet_Release`。
2. 将 `dist/MyAIPet.exe` 和 `config.ini` 放入该文件夹。
3. （可选）写一个 `README.txt` 说明：
   - 双击 EXE 运行。
   - 修改 `config.ini` 中的 API Key 等设置。
   - 退出方法：鼠标移到任务栏图标上右键关闭，或按 `Alt+F4`。

4. 将 `MyAIPet_Release` 文件夹压缩为 zip，发送给接收者。

---

**完成！** 现在你拥有了一个能独立运行的桌面AI像素宠物挂件。
