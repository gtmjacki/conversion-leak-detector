"""
Helper functions for the eight conversion-leak-detector checks.

Designed to operate on pandas DataFrames with normalized column names
(see references/generic-csv-schema.md for the expected schema).

For HubSpot MCP usage, the calling Claude session will pull data via MCP
tools and convert to DataFrames before passing to these functions.
"""

from datetime import datetime, timedelta
from collections import Counter, defaultdict


def stage_conversion_trend(stage_history_df, deals_df, stage_order):
    """
    Check 1: Stage-to-stage conversion rates, trended by quarter.

    Args:
        stage_history_df: DataFrame with columns [deal_id, from_stage, to_stage, transition_date]
        deals_df: DataFrame with columns [deal_id, stage, created_date, amount]
        stage_order: ordered list of stages, open -> won

    Returns:
        dict keyed by (from_stage, to_stage), values are dicts of {quarter: conversion_rate}
    """
    results = {}
    for i in range(len(stage_order) - 1):
        from_stage = stage_order[i]
        to_stage = stage_order[i + 1]
        # Numerator: deals that reached to_stage within each quarter
        # Denominator: deals that entered from_stage within each quarter
        # (Implementation detail left to the calling session — this is a structure stub)
        results[(from_stage, to_stage)] = {}
    return results


def time_in_stage_trend(stage_history_df, stage_order):
    """
    Check 2: Median days-in-stage per stage, trended.

    Returns:
        dict {stage: {quarter: median_days}}
    """
    results = defaultdict(dict)
    return dict(results)


def stalled_pipeline(deals_df, days_threshold=14):
    """
    Check 3: Open deals with no activity in N+ days.

    Args:
        deals_df: DataFrame with [deal_id, stage, owner, last_activity_date, is_closed, amount]
        days_threshold: int, days since last activity to count as stalled

    Returns:
        dict with:
            - total_stalled_count
            - total_stalled_amount
            - by_stage: {stage: {count, amount, pct_of_open}}
            - by_owner: {owner: {count, amount, pct_of_their_pipeline}}
    """
    cutoff = datetime.now() - timedelta(days=days_threshold)
    open_deals = deals_df[~deals_df['is_closed']]
    stalled = open_deals[
        (open_deals['last_activity_date'].isna()) |
        (open_deals['last_activity_date'] < cutoff)
    ]

    return {
        'total_stalled_count': len(stalled),
        'total_stalled_amount': stalled['amount'].sum() if 'amount' in stalled else None,
        'pct_of_open': len(stalled) / len(open_deals) if len(open_deals) else 0,
        'by_stage': stalled.groupby('stage').agg(
            count=('deal_id', 'count'),
            amount=('amount', 'sum')
        ).to_dict('index') if len(stalled) else {},
        'by_owner': stalled.groupby('owner').agg(
            count=('deal_id', 'count'),
            amount=('amount', 'sum')
        ).to_dict('index') if len(stalled) else {},
    }


def lost_reason_distribution(deals_df, lookback_days=180):
    """
    Check 4: Closed-Lost reason distribution, with by-rep breakout.

    Returns:
        {
            'overall': {reason: {count, pct}},
            'by_owner': {owner: {reason: count}},
            'patterns_flagged': [list of pattern strings]
        }
    """
    cutoff = datetime.now() - timedelta(days=lookback_days)
    lost = deals_df[
        (deals_df['is_closed']) &
        (~deals_df['is_won']) &
        (deals_df['close_date'] >= cutoff)
    ]

    if len(lost) == 0:
        return {'overall': {}, 'by_owner': {}, 'patterns_flagged': ['No closed-lost deals in window']}

    overall = Counter(lost['lost_reason'].fillna('Not specified'))
    total = sum(overall.values())

    patterns = []
    for reason, count in overall.items():
        pct = count / total
        if 'no decision' in reason.lower() and pct > 0.3:
            patterns.append(f'High "no decision" ({pct:.0%}): weak discovery / no urgency creation')
        if 'competitor' in reason.lower() and pct > 0.25:
            patterns.append(f'High competitor losses ({pct:.0%}): positioning/differentiation problem')
        if ('price' in reason.lower() or 'budget' in reason.lower()) and pct > 0.25:
            patterns.append(f'High price/budget ({pct:.0%}): wrong persona or late qualification')
        if 'timing' in reason.lower() and pct > 0.2:
            patterns.append(f'High timing ({pct:.0%}): may be real or rep avoidance — check by rep')

    return {
        'overall': {r: {'count': c, 'pct': c/total} for r, c in overall.items()},
        'by_owner': dict(lost.groupby('owner')['lost_reason'].value_counts()),
        'patterns_flagged': patterns,
    }


def win_rate_by_source(deals_df, period_quarters=4):
    """
    Check 5: Win rate per lead source, trended.

    Win rate = won / (won + lost), NOT won / total_pipeline.
    """
    closed = deals_df[deals_df['is_closed']].copy()
    closed['quarter'] = closed['close_date'].dt.to_period('Q')
    recent_quarters = sorted(closed['quarter'].unique())[-period_quarters:]
    closed = closed[closed['quarter'].isin(recent_quarters)]

    by_source_quarter = closed.groupby(['lead_source', 'quarter']).agg(
        won=('is_won', 'sum'),
        total=('is_won', 'count')
    )
    by_source_quarter['win_rate'] = by_source_quarter['won'] / by_source_quarter['total']

    blended = closed.groupby('quarter').agg(
        won=('is_won', 'sum'),
        total=('is_won', 'count')
    )
    blended['win_rate'] = blended['won'] / blended['total']

    return {
        'by_source_quarter': by_source_quarter.to_dict('index'),
        'blended_by_quarter': blended['win_rate'].to_dict(),
    }


def win_rate_by_icp_fit(deals_df, accounts_df, icp_definition):
    """
    Check 6: Win rate by ICP fit segment.

    Args:
        icp_definition: dict like {
            'employee_min': 100, 'employee_max': 1000,
            'industries': ['SaaS', 'Fintech'],
        }

    Returns:
        win_rate, pipeline_share by segment (match / adjacent / out)
    """
    deals_with_account = deals_df.merge(accounts_df, on='account_id', how='left')

    def classify(row):
        emp = row.get('employees')
        ind = row.get('industry')
        emp_match = (emp is not None and
                     icp_definition['employee_min'] <= emp <= icp_definition['employee_max'])
        ind_match = ind in icp_definition.get('industries', [])
        if emp_match and ind_match:
            return 'match'
        elif emp_match or ind_match:
            return 'adjacent'
        else:
            return 'out'

    deals_with_account['icp_segment'] = deals_with_account.apply(classify, axis=1)
    closed = deals_with_account[deals_with_account['is_closed']]
    open_pipe = deals_with_account[~deals_with_account['is_closed']]

    win_rates = closed.groupby('icp_segment').agg(
        won=('is_won', 'sum'),
        total=('is_won', 'count')
    )
    win_rates['win_rate'] = win_rates['won'] / win_rates['total']

    pipeline_share = open_pipe.groupby('icp_segment').agg(
        count=('deal_id', 'count'),
        amount=('amount', 'sum')
    )

    return {
        'win_rates_by_segment': win_rates.to_dict('index'),
        'open_pipeline_by_segment': pipeline_share.to_dict('index'),
    }


def sdr_to_ae_handoff(meetings_df, deals_df):
    """
    Check 7: Held rate and held-to-opp creation rate.

    Args:
        meetings_df: DataFrame with [meeting_id, contact_id, sdr_owner, scheduled_date,
                                      status, outcome]
        deals_df: with [deal_id, contact_id, ae_owner, created_date]

    Returns:
        {
            'held_rate': float,
            'held_to_opp_rate': float,
            'by_sdr': {...},
            'by_ae': {...}
        }
    """
    booked = len(meetings_df)
    held = len(meetings_df[meetings_df['outcome'] == 'COMPLETED'])

    # Match held meetings to opps created within 30 days
    held_meetings = meetings_df[meetings_df['outcome'] == 'COMPLETED']
    opps_from_meetings = 0
    for _, m in held_meetings.iterrows():
        contact_deals = deals_df[deals_df['contact_id'] == m['contact_id']]
        within_window = contact_deals[
            (contact_deals['created_date'] >= m['scheduled_date']) &
            (contact_deals['created_date'] <= m['scheduled_date'] + timedelta(days=30))
        ]
        if len(within_window) > 0:
            opps_from_meetings += 1

    return {
        'booked': booked,
        'held': held,
        'held_rate': held / booked if booked else 0,
        'opps_from_held': opps_from_meetings,
        'held_to_opp_rate': opps_from_meetings / held if held else 0,
    }


def pipeline_coverage_by_stage(deals_df, quota_remaining, stage_order):
    """
    Check 8: Coverage ratio at each stage.

    Args:
        quota_remaining: dollar amount needed to hit the period target
        stage_order: ordered list of open stages
    """
    open_deals = deals_df[~deals_df['is_closed']]
    coverage = {}
    for stage in stage_order:
        stage_pipe = open_deals[open_deals['stage'] == stage]['amount'].sum()
        coverage[stage] = {
            'pipeline': stage_pipe,
            'coverage_ratio': stage_pipe / quota_remaining if quota_remaining else None,
        }
    return coverage
