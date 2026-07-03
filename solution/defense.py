"""
Your defense. Implement register(ctx) and a handler per event type.
See ../README.md for the full interface + toolkit reference, and
../RULES.md before you start.
"""
from api import Verdict
import sys

def register(ctx):
    ctx.on("data_batch", check_data_batch)
    ctx.on("contract_checkpoint", check_contract_checkpoint)
    ctx.on("lineage_run", check_lineage_run)
    ctx.on("feature_materialization", check_feature_materialization)
    ctx.on("embedding_batch", check_embedding_batch)

def check_data_batch(payload, ctx):
    res = ctx.tools.batch_profile(payload["batch_id"])
    if "error" in res:
        return Verdict(alert=False, pillar="checks")
        
    base = ctx.baseline
    # Check row counts
    if res.get("row_count", 0) < base.row_count_min or res.get("row_count", 0) > base.row_count_max:
        return Verdict(alert=True, pillar="checks")
        
    # Check mean amount
    if res.get("mean_amount", 0) < base.mean_amount_min or res.get("mean_amount", 0) > base.mean_amount_max:
        return Verdict(alert=True, pillar="checks")
        
    # Check staleness
    if res.get("staleness_min", 0) > base.staleness_min_max:
        return Verdict(alert=True, pillar="checks")
        
    # Check null rates
    null_rates = res.get("null_rate", {})
    for col, rate in null_rates.items():
        if rate > base.null_rate_max:
            return Verdict(alert=True, pillar="checks")
            
    return Verdict(alert=False, pillar="checks")

def check_contract_checkpoint(payload, ctx):
    res = ctx.tools.contract_diff(payload["contract_id"], payload["checkpoint_batch_id"])
    if "error" in res:
        return Verdict(alert=False, pillar="contracts")
        
    if len(res.get("violations", [])) > 0:
        return Verdict(alert=True, pillar="contracts")
        
    if res.get("freshness_delay_min", 0) > ctx.baseline.freshness_delay_max_min:
        return Verdict(alert=True, pillar="contracts")
        
    return Verdict(alert=False, pillar="contracts")

def check_lineage_run(payload, ctx):
    res = ctx.tools.lineage_graph_slice(payload["run_id"])
    if "error" in res:
        return Verdict(alert=False, pillar="lineage")
        
    if res.get("duration_ms", 0) > ctx.baseline.lineage_duration_ms_max:
        return Verdict(alert=True, pillar="lineage")
        
    if len(res.get("actual_upstream", [])) == 0:
        return Verdict(alert=True, pillar="lineage")
        
    if res.get("actual_downstream_count", 1) == 0:
        return Verdict(alert=True, pillar="lineage")
        
    return Verdict(alert=False, pillar="lineage")

def check_feature_materialization(payload, ctx):
    res = ctx.tools.feature_drift(payload["feature_view"], payload["batch_id"])
    if "error" in res:
        return Verdict(alert=False, pillar="ai_infra")
        
    if res.get("mean_shift_sigma", 0) > ctx.baseline.feature_mean_shift_sigma_max:
        return Verdict(alert=True, pillar="ai_infra")
        
    return Verdict(alert=False, pillar="ai_infra")

def check_embedding_batch(payload, ctx):
    res = ctx.tools.embedding_drift(payload["corpus"], payload["chunk_batch_id"])
    if "error" in res:
        return Verdict(alert=False, pillar="ai_infra")
        
    if res.get("centroid_shift", 0) > ctx.baseline.embedding_centroid_shift_max:
        return Verdict(alert=True, pillar="ai_infra")
        
    if res.get("avg_doc_age_days", 0) > ctx.baseline.corpus_avg_doc_age_days_max:
        return Verdict(alert=True, pillar="ai_infra")
        
    return Verdict(alert=False, pillar="ai_infra")
