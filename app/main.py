import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import advanced Copilot backend
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "backend"))
import traceback
copilot_import_error = None
try:
    from backend.copilot import ask_copilot
except Exception as e:
    ask_copilot = None
    copilot_import_error = f"{type(e).__name__}: {e}\n{traceback.format_exc()}"

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import uvicorn
import pandas as pd
from app.modules.pricing.pricing_orchestrator import run_pricing_pipeline

app = FastAPI(title="IQ-EQ Pricing Engine")

CSV_PATH = os.path.join("data", "New", "copilot_mandates.csv")

class PricingRequest(BaseModel):
    scope: dict

class ChatRequest(BaseModel):
    message: str

@app.post("/run/pricing")
async def run_pricing(body: PricingRequest):
    """Run pricing pipeline with scoped inputs."""
    try:
        results = await run_pricing_pipeline(body.scope)
        return results
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

def render_html_table(headers, alignments, rows) -> str:
    # Build styled table element matching the UI's theme
    html = '<table style="width:100%; border-collapse:collapse; margin-top:8px; margin-bottom:8px; font-family:var(--mono); font-size:0.7rem; color:var(--text);">'
    
    # Render Thead
    html += '<thead style="border-bottom:1px solid var(--border); color:var(--text3); font-weight:600;"><tr>'
    for i, h in enumerate(headers):
        align = alignments[i] if i < len(alignments) else 'left'
        html += f'<th style="padding:5px 6px; text-align:{align};">{h}</th>'
    html += '</tr></thead>'
    
    # Render Tbody
    html += '<tbody>'
    for row in rows:
        html += '<tr style="border-bottom:1px solid var(--border);">'
        for i, cell in enumerate(row):
            align = alignments[i] if i < len(alignments) else 'left'
            cell_style = f'padding:5px 6px; text-align:{align};'
            val_lower = cell.strip().lower()
            if val_lower == 'won' or val_lower == 'yes':
                cell_style += ' color:var(--green); font-weight:600;'
            elif val_lower == 'lost' or val_lower == 'no':
                cell_style += ' color:var(--red); font-weight:600;'
            html += f'<td style="{cell_style}">{cell}</td>'
        html += '</tr>'
    html += '</tbody></table>'
    return html

def markdown_to_html(text: str) -> str:
    import re
    # Bold **text** -> <strong>text</strong>
    text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
    # Inline code `code` -> <code>...</code>
    text = re.sub(r'`(.*?)`', r'<code style="font-family:var(--mono); background:var(--surface3); padding:2px 4px; border-radius:3px; font-size:0.75rem; color:var(--text);">\1</code>', text)
    
    lines = text.split('\n')
    processed_lines = []
    
    in_list = False
    in_table = False
    table_header = []
    table_alignments = []
    table_rows = []
    
    for line in lines:
        stripped = line.strip()
        
        # Check table row
        is_table_row = stripped.startswith('|') and stripped.endswith('|')
        
        if in_table and not is_table_row:
            # Close active table
            html_table = render_html_table(table_header, table_alignments, table_rows)
            processed_lines.append(html_table)
            in_table = False
            table_header = []
            table_alignments = []
            table_rows = []
            
        # Check list item
        is_list_item = stripped.startswith('- ') or stripped.startswith('* ') or stripped.startswith('— ')
        if in_list and not is_list_item:
            processed_lines.append('</ul>')
            in_list = False
            
        if is_table_row:
            cells = [c.strip() for c in stripped.split('|')[1:-1]]
            if not in_table:
                # Filter out empty cells caused by leading/trailing pipes
                table_header = cells
                in_table = True
            elif not table_alignments:
                # Separator row
                for cell in cells:
                    cell = cell.strip()
                    if cell.startswith(':') and cell.endswith(':'):
                        table_alignments.append('center')
                    elif cell.endswith(':'):
                        table_alignments.append('right')
                    else:
                        table_alignments.append('left')
            else:
                table_rows.append(cells)
                
        elif is_list_item:
            # Determine prefix length
            item_text = stripped[2:].strip()
            if not in_list:
                processed_lines.append('<ul style="margin: 8px 0; padding-left: 20px; color: var(--text);">')
                in_list = True
            processed_lines.append(f'<li style="margin-bottom: 4px;">{item_text}</li>')
            
        elif stripped.startswith('## '):
            processed_lines.append(f'<h4 style="margin-top: 12px; margin-bottom: 6px; color: var(--text); font-weight: 600; font-size: 0.85rem;">{stripped[3:].strip()}</h4>')
            
        elif stripped.startswith('### '):
            processed_lines.append(f'<h5 style="margin-top: 10px; margin-bottom: 4px; color: var(--text); font-weight: 600; font-size: 0.8rem;">{stripped[4:].strip()}</h5>')
            
        else:
            if stripped:
                processed_lines.append(stripped)
            else:
                processed_lines.append('')
                
    # Clean up trailing blocks
    if in_table:
        html_table = render_html_table(table_header, table_alignments, table_rows)
        processed_lines.append(html_table)
    if in_list:
        processed_lines.append('</ul>')
        
    # Reassemble and add line breaks outside block elements
    final_output = []
    for line in processed_lines:
        trimmed = line.strip()
        if not trimmed:
            final_output.append('<br>')
        elif trimmed.startswith('<table') or trimmed.startswith('<tr') or trimmed.startswith('</tr') or trimmed.startswith('<td') or trimmed.startswith('</td') or trimmed.startswith('<th') or trimmed.startswith('</th') or trimmed.startswith('<thead') or trimmed.startswith('</thead') or trimmed.startswith('<tbody') or trimmed.startswith('</tbody') or trimmed.endswith('</table>') or trimmed.startswith('<ul') or trimmed.startswith('</ul>') or trimmed.startswith('<li') or trimmed.startswith('</li>') or trimmed.startswith('<h4') or trimmed.startswith('<h5'):
            final_output.append(line)
        else:
            final_output.append(line + '<br>')
            
    return '\n'.join(final_output)

@app.post("/run/copilot_chat")
async def copilot_chat(body: ChatRequest):
    """Answers chatbot queries using the advanced Copilot RAG backend."""
    if not ask_copilot:
        err_msg = f"Advanced Copilot backend not found.<br><br><strong>Import Error:</strong><br><pre style='white-space: pre-wrap; font-family: monospace; font-size: 0.7rem;'>{copilot_import_error}</pre>" if copilot_import_error else "Advanced Copilot backend not found."
        return {"html": err_msg, "meta": "SYSTEM_ERROR"}
        
    try:
        res = ask_copilot(body.message)
    except Exception as e:
        return {"html": f"Copilot error: {e}", "meta": "ERROR"}
    
    answer = res.get("answer", "I couldn't process that.")
    mandates = res.get("mandates_used", [])
    q_type = res.get("query_type", "UNKNOWN")
    
    # Format Markdown to HTML for the UI
    html = markdown_to_html(answer)
    
    # Render referenced mandates table matching the UI's theme
    if mandates:
        html += "<br><br><strong>Referenced Data</strong><br>"
        html += "<table style='width:100%;border-collapse:collapse;margin-top:8px;font-family:var(--mono);font-size:0.7rem;'>"
        
        if q_type == "EXCEPTION_GOVERNANCE":
            html += "<thead><tr style='border-bottom:1px solid var(--border);color:var(--text3)'><th style='padding:4px 6px;text-align:left'>RM</th><th style='padding:4px 6px;text-align:right'>Avg Disc.</th><th style='padding:4px 6px;text-align:right'>Mandates</th><th style='padding:4px 6px;text-align:right'>Lost</th></tr></thead>"
            html += "<tbody>"
            for m in mandates:
                disc = m.get('avg_discount_bps', 0)
                col = "var(--red)" if disc > 15 else ("var(--amber)" if disc > 10 else "var(--green)")
                html += f"<tr style='border-bottom:1px solid var(--border)'><td style='padding:5px 6px;color:var(--text)'>{m.get('rm_name')}</td><td style='padding:5px 6px;text-align:right;color:{col}'>{disc:.1f} bps</td><td style='padding:5px 6px;text-align:right'>{m.get('mandates')}</td><td style='padding:5px 6px;text-align:right'>{m.get('lost_count')}</td></tr>"
            html += "</tbody>"
            
        elif q_type == "PORTFOLIO_REPRICING":
            html += "<thead><tr style='border-bottom:1px solid var(--border);color:var(--text3)'><th style='padding:4px 6px;text-align:left'>Mandate</th><th style='padding:4px 6px;text-align:right'>Fee</th><th style='padding:4px 6px;text-align:right'>Expected</th><th style='padding:4px 6px;text-align:right'>Gap</th></tr></thead>"
            html += "<tbody>"
            for m in mandates:
                html += f"<tr style='border-bottom:1px solid var(--border)'><td style='padding:5px 6px;color:var(--text)'>{m.get('fund_name', m.get('mandate_id'))}</td><td style='padding:5px 6px;text-align:right'>{m.get('fee_bps')} bps</td><td style='padding:5px 6px;text-align:right'>{m.get('expected_fee_bps')} bps</td><td style='padding:5px 6px;text-align:right;color:var(--amber)'>{m.get('fee_gap_bps')} bps</td></tr>"
            html += "</tbody>"
            
        else:
            html += "<thead><tr style='border-bottom:1px solid var(--border);color:var(--text3)'><th style='padding:4px 6px;text-align:left'>Mandate</th><th style='padding:4px 6px;text-align:right'>AUM</th><th style='padding:4px 6px;text-align:right'>Fee Bps</th><th style='padding:4px 6px;text-align:right'>Outcome</th></tr></thead>"
            html += "<tbody>"
            for m in mandates:
                out_col = "var(--green)" if str(m.get('outcome')).strip().lower() == "won" else "var(--red)"
                aum = m.get('aum_usd_m', 0)
                html += f"<tr style='border-bottom:1px solid var(--border)'><td style='padding:5px 6px;color:var(--text)'>{m.get('fund_name')}</td><td style='padding:5px 6px;text-align:right'>${aum}M</td><td style='padding:5px 6px;text-align:right'>{m.get('fee_bps')} bps</td><td style='padding:5px 6px;text-align:right;color:{out_col}'>{m.get('outcome')}</td></tr>"
            html += "</tbody>"
            
        html += "</table>"
        
    return {
        "html": html,
        "meta": f"{q_type} · {len(mandates)} Refs"
    }

@app.get("/run/scenarios")
async def get_scenarios():
    """Returns presets loaded dynamically from scoping_inputs.csv."""
    path = os.path.join("data", "New", "scoping_inputs.csv")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="scoping_inputs.csv not found")
    try:
        df = pd.read_csv(path)
        
        # Load accounts.csv to check status
        accounts_path = os.path.join("data", "New", "accounts.csv")
        new_account_ids = set()
        if os.path.exists(accounts_path):
            acct_df = pd.read_csv(accounts_path)
            if "account_status" in acct_df.columns:
                new_account_ids = set(acct_df[acct_df["account_status"] == "new"]["account_id"])

        # Load cross_tab_signals.csv to get signals
        signals_path = os.path.join("data", "New", "cross_tab_signals.csv")
        signals_map = {}
        if os.path.exists(signals_path):
            sig_df = pd.read_csv(signals_path)
            for _, sig_row in sig_df.iterrows():
                acct_id = str(sig_row["account_id"])
                signals_map[acct_id] = {
                    "incumbent": int(sig_row["incumbent"]) if not pd.isna(sig_row["incumbent"]) else 0,
                    "days_since_fund_launch": int(sig_row["days_since_fund_launch"]) if not pd.isna(sig_row["days_since_fund_launch"]) else None
                }

        scenarios = []
        for _, row in df.iterrows():
            mods = [m.strip() for m in str(row["modules"]).split("|") if m.strip()]
            mod_mapping = {
                "fund_admin": "Fund Admin",
                "aifm": "AIFM",
                "depositary": "Depositary",
                "middle_office": "Middle Office",
                "transfer_ag": "Transfer Agency",
                "esg_report": "ESG"
            }
            ui_mods = [mod_mapping.get(m, m) for m in mods]
            
            acct_id = str(row["account_id"])
            is_new = acct_id in new_account_ids
            
            sig_info = signals_map.get(acct_id, {"incumbent": 0, "days_since_fund_launch": None})
            incumbent_val = sig_info["incumbent"]
            days_since = sig_info["days_since_fund_launch"]
            
            # Formulate tenure
            if is_new:
                tenure_str = "0 yrs"
            else:
                if days_since is not None:
                    tenure_str = f"{max(1, round(days_since / 365))} yrs"
                else:
                    acct_num = sum(ord(c) for c in acct_id)
                    tenure_str = f"{(acct_num % 4) + 2} yrs"
            
            # Formulate onboarding speed
            health_val = float(row["account_health"]) if not pd.isna(row["account_health"]) else 0.5
            if is_new:
                onboarding_speed = "N/A"
            else:
                if health_val >= 0.6:
                    onboarding_speed = "Fast (35d avg)"
                elif health_val >= 0.4:
                    onboarding_speed = "Standard (55d avg)"
                else:
                    onboarding_speed = "Slow (75d avg)"
                    
            # Playbook mapper
            bucket_val = str(row["bucket"]).strip() if not pd.isna(row["bucket"]) else "B"
            playbook_map = {
                "A": "Pricing playbook: anchor-and-expand — lean into appetite, defend the relationship hard.",
                "B": "Pricing playbook: nurture-and-cross-sell — showcase breadth, expand footprint.",
                "C": "Pricing playbook: value-renegotiation — protect margin floors, address service leakage.",
                "D": "Pricing playbook: tactical-retention — match competitor pressure, optimize Year 1 fees."
            }
            playbook_str = playbook_map.get(bucket_val, "Pricing playbook: nurture-and-cross-sell — focus on relationships, build trust.")
            
            scenarios.append({
                "id": str(row["scenario_id"]),
                "account_id": acct_id,
                "name": str(row["prospect_name"]),
                "jur": str(row["jurisdiction"]),
                "ft": str(row["fund_type"]),
                "cx": "complex" if str(row["complexity"]).strip().lower() == "complex" else "standard",
                "aum": float(row["aum_eur"]) / 1e6 if not pd.isna(row["aum_eur"]) else 100.0,
                "ents": int(row["num_entities"]) if not pd.isna(row["num_entities"]) else 1,
                "invs": int(row["num_investors"]) if not pd.isna(row["num_investors"]) else 1,
                "nav": str(row["nav_frequency"]),
                "mods": ui_mods,
                "is_new": is_new,
                "propensity": float(row["propensity"]) if not pd.isna(row["propensity"]) else 0.5,
                "confidence": str(row["confidence"]).strip().capitalize() if not pd.isna(row["confidence"]) else "Med",
                "bucket": bucket_val,
                "account_health": health_val,
                "incumbent": incumbent_val == 1,
                "tenure": tenure_str,
                "onboarding_speed": onboarding_speed,
                "playbook": playbook_str
            })
        return scenarios
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Ensure static dir exists
os.makedirs("app/static", exist_ok=True)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.mount("/data", StaticFiles(directory="data"), name="data")

@app.get("/")
def read_root():
    return FileResponse("app/static/index.html")

if __name__ == "__main__":
    print("Starting server... open http://127.0.0.1:8011 in your browser.")
    uvicorn.run(app, host="127.0.0.1", port=8011)
