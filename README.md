# Kaggle Superstore BI Dashboard

An interactive Business Intelligence web app built with **Streamlit**, **Plotly**, and **Pandas** on the real Kaggle **Sample - Superstore** dataset (9,994 records across 2014–2017).

## Live App
- **Streamlit Community Cloud:** [Launch Live Dashboard](https://superstore-kaggle-bi-emrz9se2z7xqlu8a5bscss.streamlit.app/)

## Key Business Takeaways
1. **Top & Bottom Profit Sub-Categories:** *Copiers* lead total profit ($55,617.82), while *Tables* (-$17,725.48) drag down furniture profitability.
2. **Heavy Discounting Hurts Profit:** Orders with zero discount average $66.90 in profit, whereas orders discounted 30% or more average -$97.18 in profit.
3. **Shipping Speed by Mode:** Average transit time is 0.04 days for *Same Day*, 2.18 days for *First Class*, 3.24 days for *Second Class*, and 5.01 days for *Standard Class*.

## Run Locally
```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
## Dashboard Preview

![Dashboard Overview](<Screenshot 2026-12-03 010409.png>)

![Dashboard Charts & Breakdown](<Screenshot 2026-12-03 010433.png>)
