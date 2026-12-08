"""Generates tests/fixtures/sheet.csv — a SYNTHETIC sheet that mirrors the live
layout (header row 2, section rows, totals, notes) with made-up values.
No real newsletter data is stored in this repository."""
import csv, io

W = 40
def L(c):
    n = 0
    for ch in c: n = n * 26 + ord(ch) - 64
    return n - 1

def row(**cells):
    r = [''] * W
    for k, v in cells.items(): r[L(k)] = v
    return r

out = [
    row(A='Synthetic Test Portfolio ', I='Fixture only'),
    row(B='Stock', C='Hard cash % of Target. patrons ignore negative numbers', D='Shares Held at Cur Price % of Target Cash',
        E='Cur Value - % of Port', F='Singularity Impact - From +100% to -100%', G='Target for Patrons', H='Share Dilution %',
        I='Ticker / Charts Link', J='BUYING RANGE', L='% from Top of Buying Range', M='Last Price', N='STOCK STATUS - AUTO UPDATED',
        O='When to Trim', S='% Devia -tion from ATH', T='Drawdown 2021-22', X='Earnings Growth Factor', Y='EGF !2M',
        Z='EGF Dir of Travel', AA='EGF Dir of Travel', AE='P/E Ratio', AF='P/E percent of range', AG='Forward PE Percent of Range'),
    row(A='Accumulate and Distribute', C='Dates - When Columns last Updated', L='1-Dec', M='1-Dec', N='1-Dec'),
    row(A='PRIMARY', B='Recession Hit', J='From', K='To', O='Mechanism'),
]
data = [
    # section, A, name, C, D, F, I, J, K, M, N, S
    ('PRIMARY', '1', 'NVIDIA', '120%', '', '85%', 'NVDA', '$100.0', '$80.0', '$101', 'GETTING LUCKY BUYS', '-45%'),
    ('PRIMARY', '2', 'Microsoft', '30%', '50%', '40%', 'MSFT', '$300', '$260', '$350', 'HOLD', '-10%'),
    ('PRIMARY', '3', 'ASML', '10%', '70%', '95%', 'ASML', '$1,000', '$900', '$1,050', 'NEAR BUY', '-30%'),
    ('PRIMARY', '4', 'AMD', '-140%', '1%', '70%', 'AMD', '$200.0', '$150.0', '$260', 'Back up the Truck', '−41 %'),
    ('PRIMARY', '5', 'Broadcom', '-41%', '118%', '80%', 'AVGO', '$200.0', '$180.0', '$240', 'TRIM TARGET', '-5%'),
    ('SECONDARY', '6', 'KLAC', '-14%', '52%', '(20%)', 'KLAC', '$100', '$90', '$110', 'Near Trim', '-27%'),
    ('SECONDARY', '7', 'Lam Research', '-37%', '52%', '-60%', 'LRCX', '$150.0', '$130.0', '$160', 'NEAR TRIM', '-41%'),
    ('SECONDARY', '8', 'Amazon', '1%', '49%', '50%', 'AMZN', '$190.0', '$170.0', '$200', 'NEAR TRIM', '-10%'),
    ('SECONDARY', '9', 'Apple', '-2%', '1%', '-50%', 'AAPL', '$200.0', '$170.0', '$260', 'TRIM TARGET', '-2%'),
    ('SECONDARY', '10', 'Samsung', '-35%', '0%', '150%', 'SMSN.L I', '$2,000.00', '$1,600.00', '$2,400', 'HOLD', '-30%'),
    ('TECH FUNDS', '1', 'SMT Inv. Trust', '-34%', '0%', '60%', 'SMT - L SI', '£9.50', '£8.06', '£12.07', 'TRIM TARGET', '-9%'),
    ('TECH FUNDS', '2', 'RBTX', '-43%', '0%', '15%', 'RBTX.L IS', 'xxx', 'xxx', '£14.15', 'HOLD', '-19%'),
    ('GLOBAL WARMING MEGA-TREND', 'Uranium', 'CCJ', '-13%', '43%', '85%', '', '$82.0', '$70.0', '$64.96', 'DEEP VALUE BUY', '-52%'),
    ('GLOBAL WARMING MEGA-TREND', 'Lithium', 'ALB', '68%', '', '-20%', '', '$90.0', '$60.0', '$83.00', 'GETTING LUCKY BUYS', '-75%'),
    ('GLOBAL WARMING MEGA-TREND', 'Solar', 'FSLR', '159%', '', '-55%', '', '$192.0', '$144.0', '$146.18', 'Getting  Lucky  Buys', '-54%'),
    ('Medium Risk Stocks', 'Trender', 'Jabil', '3%', '21%', '60%', 'JBL', '$238.0', '$180.0', '$236.25', 'BUY ZONE', '-45%'),
    ('Medium Risk Stocks', 'Trender', 'Cirrus Logic', '36%', '', '-15%', 'CRUS', '$112.0', '$86.0', '$106.18', 'buy zone', '-41%'),
    ('Medium Risk Stocks', 'Range Trader', 'Baidu', '171%', '', '20%', 'BIDU 9888', '$108.0', '$88.0', '$63.15', 'BACKUP THE TRUCK', '-82%'),
    ('Medium Risk Stocks', 'Range Trader', 'Prosus NV', '76%', '', '-70%', 'PRX.NV', '€39.00', '€34.00', '€31.67', 'Buy Zone', '-51%'),
    ('Medium Risk Stocks', 'Range Trader', 'Takeda', '89%', '', '', 'TAK', '$13.0', '$12.0', '$22.58', 'HOLD', '-28%'),
    ('Medium Risk Stocks', 'Trender', 'Logitech', '9%', '', '-45%', 'LOGI', '$86.0', '$66.0', '$102.18', 'HOLD', '-27%'),
    ('Medium Risk Stocks', 'Trender', 'Flex', '45%', '68%', '-5%', 'FLEX', '$70.0', '$42.0', '$70.31', 'NEAR BUY', '-58%'),
    ('Stocks to  De-Risk - AI Danger Zone!', '', 'PATH', '40%', '', '-80%', '', '$10.5', '$9.0', '$10.58', 'DE-RISK', ''),
    ('Stocks to  De-Risk - AI Danger Zone!', '', 'Intuit (INTU)', '138%', '', '-65%', '', '$278.0', '$242.0', '$281.95', 'DE-RISK', '-57%'),
    ('Stocks to  De-Risk - AI Danger Zone!', '', 'Adobe (ADBE)', '137%', '', '-55%', '', '$216.0', '$190.0', '$220.76', 'HOLD', '-37%'),
    ('Stocks to  De-Risk - AI Danger Zone!', 'Trender', 'HP', '87%', '', '-15%', 'HPQ', '$18.6', '$16.0', '31.92', 'MOONSHOT', '-23%'),
    ('HOUSING STOCKS', 'Landlord', 'IIPR', '135%', '', '-15%', 'IIPR', '$44.0', '$38.0', '$45.44', '', '-84%'),
    ('HOUSING STOCKS', 'Land developer', 'Forestar', '61%', '', '5%', 'FOR', '$20.0', '$15.0', '#N/A', 'NEAR BUY', '-47%'),
    ('CRYPTOs', 'Cylical', 'Coinbase', '184%', '', '45%', 'COIN I', '$116.0', '$88.0', '$97.44', 'BUY ZONE', '-78%'),
    ('CRYPTOs', 'Cylical', 'MSTR', '94%', '', '0%', '', '$90.0', '$66.0', '$64.99', 'BACKUP THE TRUCK', '-88%'),
    ('CRYPTOs', 'Cylical', 'NVIDIA', '0%', '', '85%', 'NVDA', '$100.0', '$80.0', '$101', 'DEEP VALUE BUYS', '-45%'),
]
section = 'PRIMARY'
for sec, a, name, c, d, f, i, j, k, m, n, s in data:
    if sec != section:
        out.append(row(B='TARGET 25%', E='10.10%', G='27.00%'))
        out.append(row())
        out.append(row(A=sec, J='31st March 26'))
        section = sec
    out.append(row(A=a, B=name, C=c, D=d, E='0.50%', F=f, I=i, J=j, K=k, L='5%', M=m, N=n, O='Within 10% of Hgh',
                   S=s, T='-40%', X='20%', Y='30%', Z='1%', AA='-2%', AE='25.0', AF='50%', AG='40%'))
# Non-data rows the parser must skip.
out.append(row(B='S&P 500', M='$7,255', S='-8%'))
out.append(row(A='R.I.P.', B='Gone Corp', C='77%', I='GONE', M='$4.65'))
out.append(row(B='% of Port', C='Infl Rates', D='ETH', E='0.46%', F='-0.06%', J='AI Stocks', K='14.80%', L='% Invested', M='Target 70%', N='Min Exp'))
out.append(row(A='BTC   (S 20%)', B='0.91%', C='1.80%', D='ADA', E='0.21%', F='3.60%', J='Medium Risk', N='550.0%'))
out.append(row(A='https://www.patreon.com/Nadeem_Walayat'))

buf = io.StringIO()
csv.writer(buf, lineterminator='\n').writerows(out)
open('tests/fixtures/sheet.csv', 'w').write(buf.getvalue())
print(len(data), 'data rows')
