"""Synthetic prematch inputs shared by the MCP, replay and card integration tests."""

def request(mid='1234567', cutoff='2026-12-14T12:00:00+08:00', kickoff='2026-12-14 20:00',
            sha='a' * 64, probs=None, order='HDA'):
    refs = {source: {'at': cutoff, 'ref': f'{mid}/{source}/7', 'observation': text}
            for source, text in {'euro': '主胜赔率上升', 'ah': '七家平手不动，热门零低水',
                                 'ou': '小球端降水', 'fitness': '客方休息少一天，伤停已核实'}.items()}
    cases = {side: {'support': support, 'counter': counter, 'refs': sources, 'falsified': False}
             for side, (support, counter, sources) in zip('HDA', [
                 ('主方体能占优', '让盘缺少低水防守', ['fitness']),
                 ('低总进球压缩分差', '客队轮换影响后防', ['ou', 'ah']),
                 ('主方让步不足', '客方恢复时间偏短', ['ah'])])}
    cases[order[1]].update(over=order[2], why_over=(
        f"{cases[order[1]]['support']}，强于{cases[order[2]]['support']}"),
        swap_if='让步退档且两端防守反转')
    return dict(matchId=mid, db_sha256=sha, evidence_cutoff_at=cutoff, kickoff_at=kickoff,
                market_probs=probs or [.4, .36, .24], market_source='pinnacle_177',
                market_features={'ah_line_latest': 0., 'n_ah_books': 7, 'ah_fav_low_water_count': 0,
                                 'ah_unchanged': True, 'paired_delta_p_fav': -.02, 'n_ah_paired': 7},
                ah_tier='even_shallow', evidence=dict(order=list(order), cases=cases, sources=refs,
                    public_story='主场体能优势', pricing_hypothesis='假设主胜抬价吸引追捧',
                    alternative='主队伤停已计价', invalidate_if='让步恢复且热门转低水',
                    override_condition='只有对应方向的独立支撑与量化优势同时成立才改选',
                    unresolved=[], abandonment_refs=['ah', 'euro']), playbooks=[],
                risk=dict(confidence='HIGH_CONVICTION', lineup_capped=False, cross_market_capped=False,
                          conflict=False, exploration=False))


def samples(n=6):
    from datetime import datetime, timedelta
    from engines import arbiter as a

    rows = []
    for i in range(n):
        t = datetime.fromisoformat('2027-02-01T12:00:00+08:00') + timedelta(days=i//4)
        x = request(str(1000000+i), t.isoformat(), (t+timedelta(hours=4)).isoformat())
        x['market_features']['delta_p_draw_full'] = .03 if i % 2 else -.03
        rows.append(dict(match_id=x['matchId'], cutoff_time=x['evidence_cutoff_at'], kickoff_at=x['kickoff_at'],
            sales_date=t.date().isoformat(), inputs=x, result_available_at=(t+timedelta(hours=6)).isoformat(),
            settlement_status='verified', actual_1x2_primary='H', fused_probs=x['market_probs'],
            result_sha256=a.digest([x,'H']), strategy_version=a.STRATEGY,
            input_sha256=a.digest(x), outcome='D' if i % 2 else 'H'))
    return rows
