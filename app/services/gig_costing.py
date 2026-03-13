def gig_summary(gig):
    return {
        "revenue": gig.revenue,
        "labor_cost": gig.total_labor_cost(),
        "supplies_cost": gig.total_supplies_cost(),
        "profit": gig.profit(),
    }

