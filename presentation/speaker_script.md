# Video speaker script — ProjectSem3_2025

- Deck: `presentation/ProjectSem3_2025_presentation.pptx` (14 slides, 16:9)
- Target length: **about 9 minutes**, safely under the 10-minute limit.
- Language: the course report and slides are in English; read the English text on camera.
- The same English text is stored in the PowerPoint **speaker notes** for every slide.
- Suggested pace: 125–140 words per minute, with short pauses after transitions.

---

## Slide 1 — Title (0:00–0:20)

**English (read aloud):**
Hello, my name is Jiang Shulin. In this video I present ProjectSem3_2025: a Raspberry Pi plant-monitoring setup that forecasts 30-minute humidity trends 12 hours ahead. The project covers a two-week Agile sprint, the hardware build, and a complete data and machine-learning pipeline.

**中文提示：** 开场只说三件事：姓名、项目一句话、三部分内容（Agile / 硬件 / 建模）。不要急着讲细节，控制在 20 秒内。

---

## Slide 2 — Project overview (0:20–0:55)

**English:**
The aim was simple: help water a plant at the right time. I set three objectives. First, build and validate a low-cost Raspberry Pi sensor setup. Second, prepare a reliable 30-minute dataset. Third, compare a simple linear baseline with a lightweight LSTM for a 12-hour forecast. The deliverables are source code on GitHub, fifteen figures, a Sprint workbook, a report and this video.

**中文提示：** 用“问题—目标—交付物”三拍讲。右侧四个数字卡片不用逐个念，顺口说 “about three thousand samples at 30-minute resolution” 即可。

---

## Slide 3 — Agile process (0:55–1:45)

**English:**
For the Agile process I ran one two-week Scrum sprint, from 1 to 14 December 2026. I wrote eleven user stories, from sensor research to report and video, with a total estimate of thirty-four hours. The burndown chart shows the ideal line and the actual progress. Because I could not clock every hour, actual remaining work is the estimated hours of backlog items not yet done; the method is documented in the workbook. Version history and the Sprint plan are managed with Git, GitHub and Excel.

**中文提示：** 重点解释 actual 线是 estimate-based（未完成条目的估算工时之和），不是“每小时计时”，防止老师追问。指一下右侧燃尽图的两条线。

---

## Slide 4 — Hardware (1:45–2:35)

**English:**
The hardware is a Raspberry Pi 5 with an FC-28 soil-moisture comparator board. The board gives a digital output, DO. I connect VCC to 3.3 volts on pin 1, GND to pin 6, and DO to GPIO17, pin 11. On this module DO is active-low: wet gives zero and dry gives one, which the logger records as one hundred and zero percent. The analog output AO is not used because there is no ADC. The full logger also supports DHT22 and an MCP3008, but this demo uses the digital path.

**中文提示：** 三个关键点必须说清：DO（不是 AO）、GPIO17、干湿方向（wet=0/dry=1）。接线图上的 Pin 号可配合鼠标指一下。

---

## Slide 5 — Hardware validation (2:35–3:05)

**English:**
These four photographs show the final working setup. The probe is inside the potted plant. The close-up shows the three wires to the GPIO header. The terminal output flips from zero when dry to one hundred when wet, so the digital sensor is working end to end.

**中文提示：** 这是“实物证据”页，语速放慢，指四张图：整机、盆栽、接线、终端 0/100。视频里可以在这里切 5–10 秒实物镜头。

---

## Slide 6 — Data source (3:05–3:55)

**English:**
The modelling data comes from the public COSMOS-UK dataset. I use the Alice Holt site, ALIC1, at its native 30-minute resolution, from 1 May to 1 July 2025. That gives two thousand nine hundred and twenty-nine rows. COSMOS-UK provides air temperature, relative humidity and soil volumetric water content, which map directly to the three columns used in the pipeline. The data are open under the Open Government Licence and cited as Cooper et al., 2021. I chose it because the Pi loses power at night, so continuous local collection was not possible.

**中文提示：** 强调“公开数据集 + 如实标注”。说明为什么不用 Pi 连续采集（夜间掉电），以及数据可以引用（OGL + Cooper 2021）。

---

## Slide 7 — System data flow (3:55–4:25)

**English:**
This diagram summarises the whole system. The upper green path is the hardware validation, which is evidence only. The blue path is the modelling pipeline: download the COSMOS-UK data, preprocess it, split chronologically, train Ridge and LSTM, evaluate both against persistence, and export the LSTM as a TFLite model.

**中文提示：** 用 20 秒走一遍从左到右的流程；明确绿色路径只是硬件证据，**不参与建模**。蓝色和紫色才是模型数据流。

---

## Slide 8 — Preprocessing (4:25–5:05)

**English:**
Preprocessing has three steps. I put the series on a 30-minute grid and fill short gaps by time interpolation. Then I remove spikes with a three-point median filter and smooth the result with a five-point moving average. Finally, each channel is min-max scaled to the range zero to one. The scaler bounds are saved so the same transformation can be reused. Here you can see the raw signal, including a large spike, and the denoised line underneath.

**中文提示：** 三步：重采样/插值 → 中值 + 滑动平均 → min-max。右侧图 01 可指出 spike 被削掉的地方。

---

## Slide 9 — Exploratory analysis (5:05–5:45)

**English:**
The exploratory analysis shows the main patterns. Temperature averages about fifteen degrees, humidity about seventy-six percent, and soil moisture about twenty-six percent. Temperature and humidity are negatively correlated, around minus zero point five. The time series shows a clear daily cycle and several sharp weather changes. These are exactly the patterns the forecast models need to capture.

**中文提示：** 读表里的 mean 即可，不用念 std/min/max；强调相关性 −0.52 和明显日周期。图 02 只是辅助说明。

---

## Slide 10 — Models (5:45–6:30)

**English:**
I compare two models. The Ridge baseline uses twenty-two features: lags from 30 minutes to 24 hours, rolling means and standard deviations, time-of-day sine and cosine, and cross-channel lags. It predicts all 24 future steps directly. The LSTM takes the last 48 samples, or 24 hours, of the three channels and outputs 24 steps. It has 32 units, a dense layer, dropout and early stopping, and only six thousand four hundred and fifty-six parameters. Both use the same chronological 80/20 split and predict humidity.

**中文提示：** 对照两张卡片：Ridge 的重点是 22 个工程特征 + 直接 24 步；LSTM 的重点是 48×3 输入、32 单元、早停、TFLite。强调两者用同一划分、同一目标。

---

## Slide 11 — Results (6:30–7:20)

**English:**
On the held-out last twenty percent, Ridge reaches an MAE of 7.66, RMSE 10.47 and R-squared 0.675. The LSTM reaches MAE 10.50, RMSE 13.24 and R-squared 0.481. A persistence baseline is much worse, with R-squared minus 0.533. Both learned models beat persistence, but Ridge is clearly stronger. The reason is that humidity 12 hours ahead is dominated by the current level and the daily cycle, which the lag features capture directly.

**中文提示：** 读三行指标；重点句：“Ridge 更强，但两个模型都优于 persistence”。如果时间紧，可省略最后一句原因。

---

## Slide 12 — Error analysis (7:20–7:55)

**English:**
The error analysis shows that both models make larger mistakes as the forecast horizon grows. Over the 572 test origins and 13,728 predictions, Ridge tracks the daily rise and fall more closely, while the LSTM misses some peaks. The LSTM trained down to a low training loss but generalised worse, which is overfitting on a short and weather-driven series.

**中文提示：** 左图看 12 小时窗口的波形，右图看误差随 horizon 上升。用“overfitting on a short, weather-driven series”解释 LSTM 为何不如 Ridge。

---

## Slide 13 — Challenges and improvements (7:55–8:40)

**English:**
There are five main limitations. The hardware demo gives only wet or dry states because there is no DHT22 or MCP3008. The Pi cannot run continuously at night, so the public dataset is used. COSMOS-UK is a field site, not my plant. The LSTM overfits the two-month series, and the burndown uses estimate-based actual progress because time tracking was not available. Improvements include adding the missing sensors, collecting multi-season data, regularising the LSTM, and recording real effort data.

**中文提示：** 这一页要诚实：硬件只有 DO、公开数据是代理、LSTM 过拟合、燃尽是估算进度。对应报告 Challenges 部分。

---

## Slide 14 — Conclusion and links (8:40–9:05)

**English:**
To conclude: I built a working Raspberry Pi and FC-28 setup, prepared a clean 30-minute public dataset, and compared two forecasters. Ridge was the stronger model with R-squared 0.675, but both models beat persistence. All code, data, models, figures and the Sprint workbook are on GitHub, and the repository link is on this slide. Thank you for watching.

**中文提示：** 总结三点：硬件可用、数据干净、Ridge 更强。指右上角 GitHub URL，最后说 “Thank you for watching.” 结束。

---

## Optional screen-capture insert points

If the video needs live demo footage, insert short clips without changing the narration:

| Time | Clip |
|---|---|
| 2:35–3:05 (slide 5) | 5–10 s of the Pi terminal printing dry 0.0 / wet 100.0 |
| 3:55–4:25 (slide 7) | 5–10 s of `git log --oneline` or the GitHub file list |
| 8:40–9:05 (slide 14) | 5 s of the GitHub repository page |

If you insert clips, speak a little faster on slides 6–11 or drop the optional sentences marked in the script so the total stays below 10 minutes.

## Recording checklist

1. Open the deck in PowerPoint and use **Presenter View**; the notes pane contains the English script.
2. Record at 1920×1080; use a headset microphone and a quiet room.
3. Keep the mouse still unless pointing at a chart; do not read the bullet text word for word.
4. Export MP4, check the duration is under 10:00, then upload to Bilibili.
5. Paste the Bilibili URL into the report cover and into the video link placeholder on slide 14 if you want it displayed.
