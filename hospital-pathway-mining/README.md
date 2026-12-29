# Hospital Pathway Mining

Process mining on a real hospital event log: 1,050 patients with suspected sepsis, 15,214 events.
The question: **do patients get antibiotics and the lactic acid test in time?**

![Minutes to antibiotics](results/antibiotics.png)

## Results

| Step | Target after sepsis triage | Recorded for | In time | Median |
|---|---|---|---|---|
| Antibiotics | 1 hour | 823 of 1,049 patients | **41.6 %** | 92 min |
| Lactic acid test | 3 hours | 859 of 1,049 patients | **98.7 %** | 11 min |

- The blood test is fast. The time is lost before the first antibiotics.
- Patients with organ dysfunction got antibiotics about 14 minutes earlier (median), but the 95 % interval includes zero, so this log does not prove a difference.
- 14.2 % of the released patients came back to the emergency room within 28 days.
- There are 846 different paths for 1,050 patients. A process map of everything is unreadable, so this project measures single steps.

## Testing my thesis agent's tools on this log

My master's thesis agent was built for manufacturing and order data. I connected its process mining tools to this hospital log to see what breaks in a new domain.

- **8 of 8** values from the tools match values computed directly from the raw table (patients, longest case, in-time counts, medians).
- **The general bottleneck tool misses the antibiotics delay.** It measures the wait since the *previous* event, and in 501 of 823 cases that is the IV liquid, given seconds earlier. So it reports 0.01 hours, while the median patient had waited 92 minutes since the triage.
- The general KPI tool works in whole days, which suits orders but not treatment steps. I added a tool that measures minutes between two chosen steps.
- Not done yet: a scored run with a real language model. So far the full workflow has only run with a stand-in model.

The agent's source code is not public. An overview is [here](https://github.com/rahulgupta-techlab/thesis-ai-agent-process-intelligence-overview).

## What to be careful about

- **One patient has the ID "NA".** R and pandas read it as a missing value, and the patient silently disappears. `load.py` keeps this patient, and a test checks it.
- **A missing step is not a late step.** 226 patients have no antibiotics in the log. The log does not say if they needed them, so they are shown separately.
- 139 patients had the lactic acid test before the triage. They count as in time.
- The dates were randomised for privacy, but the time between events is real. So there is no analysis by hour or weekday.
- One hospital, 2013 to 2015. These are process numbers, not medical advice.

## Run it

```bash
pip install -r requirements.txt
mkdir -p data
curl -L -o data/sepsis.rda https://raw.githubusercontent.com/cran/eventdataR/master/data/sepsis.rda
PYTHONPATH=src python scripts/run.py data/sepsis.rda
PYTHONPATH=src python -m pytest
```

## Data

Felix Mannhardt (2016): *Sepsis Cases - Event Log*. 4TU.ResearchData. https://doi.org/10.4121/uuid:915d2bfb-7e84-49ad-a286-dc35f063a460
The data is not part of this repository. It is loaded from the R package `eventdataR`.
The two time targets come from Mannhardt and Blinde (2017), *Analyzing the Trajectories of Patients with Sepsis using Process Mining*.
