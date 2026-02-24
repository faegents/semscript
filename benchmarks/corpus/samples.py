"""
samples.py — 50 hand-encoded (English, SemScript) pairs for benchmarking.

Covers: scientific claims, news headlines, business/financial, instructions,
causal chains, and comparative statements.
"""

from __future__ import annotations

# Each entry: (english_text, semscript_encoding)
SAMPLES: list[tuple[str, str]] = [
    # --- Scientific claims (1-12) ---
    (
        "Scientists at Stanford University discovered that a new compound "
        "effectively reduces inflammation in patients with rheumatoid arthritis.",
        "ORG=Stanford.sci→compound.new: inflam↓[RA.pts]",
    ),
    (
        "Researchers found that sleep deprivation increases cortisol levels "
        "and decreases immune function.",
        "[T-1] res→sleep.dep: cortisol↑; immune↓",
    ),
    (
        "The study showed that regular exercise reduces the risk of "
        "cardiovascular disease by approximately 30 percent.",
        "[T-1] exercise.reg→CVD.risk↓≈NUM=30%",
    ),
    (
        "A team at MIT developed a new material that conducts electricity "
        "at room temperature without resistance.",
        "ORG=MIT.team→material.new: elec.cond[T0; no resist]",
    ),
    (
        "Climate models predict that global temperatures will rise by "
        "2 degrees Celsius by 2050.",
        "[T+1] climate.model→temp.global↑NUM=2C[DATE=2050]",
    ),
    (
        "The virus spreads through airborne transmission and survives "
        "on surfaces for up to 72 hours.",
        "virus→spread[airborne]; survive[surface≈NUM=72h]",
    ),
    (
        "Gene editing using CRISPR-Cas9 allows precise modification of "
        "DNA sequences in living organisms.",
        "CRISPR→DNA.mod.precise[living.org]",
    ),
    (
        "High doses of vitamin D have been shown to reduce cancer risk "
        "in clinical trials.",
        "[T-1] vitD.high↑→cancer.risk↓[clinical.trial]",
    ),
    (
        "The protein binds to the receptor and triggers a signaling cascade "
        "that leads to cell death.",
        "protein→receptor.bind: signal.cascade→cell.death",
    ),
    (
        "Neuroscientists discovered that the hippocampus plays a critical role "
        "in the formation of long-term memories.",
        "[T-1] neuro.sci→hippoc: LTM.form[critical]",
    ),
    (
        "Quantum entanglement enables instantaneous information transfer "
        "between particles regardless of distance.",
        "quantum.entangle→info.transfer[instant; ¬dist]",
    ),
    (
        "The treatment reduced tumor size by 40 percent in 80 percent of patients.",
        "treat→tumor↓NUM=40%[NUM=80%.pts]",
    ),

    # --- News headlines (13-22) ---
    (
        "The Federal Reserve raised interest rates by a quarter point "
        "to combat rising inflation.",
        "ORG=Fed.Reserve→rate.int↑NUM=0.25pt: inflat↑↓",
    ),
    (
        "A magnitude 7.2 earthquake struck the coast of Japan, "
        "triggering a tsunami warning.",
        "[T-1] LOC=Japan.coast←earthquake[NUM=7.2M]→tsunami.warn",
    ),
    (
        "The United Nations Security Council voted to impose new sanctions "
        "on North Korea following missile tests.",
        "ORG=UN.SecCouncil→sanction.new[LOC=NKorea]←missile.test",
    ),
    (
        "Amazon announced plans to hire 100,000 workers ahead of the "
        "holiday shopping season.",
        "[T+1] ORG=Amazon→hire↑NUM=100k[holiday.season]",
    ),
    (
        "Wildfires in California destroyed over 500 homes and forced "
        "thousands to evacuate.",
        "[T-1] LOC=California.wildfire→NUM=500+homes.destroy; evac.mass",
    ),
    (
        "The prime minister resigned following a vote of no confidence "
        "in parliament.",
        "[T-1] PERSON=PM→resign←no.conf.vote[parliament]",
    ),
    (
        "Oil prices surged to their highest level in three years amid "
        "supply disruptions in the Middle East.",
        "oil.price↑[NUM=3yr.high]: supply.disrupt[LOC=MidEast]",
    ),
    (
        "A new vaccine has shown 95 percent efficacy in Phase 3 clinical trials.",
        "vaccine.new→efficacy=NUM=95%[Phase3.trial]",
    ),
    (
        "The election results were disputed, leading to protests in "
        "the capital city.",
        "[T-1] election.result←dispute→protest[LOC=capital]",
    ),
    (
        "Tech stocks fell sharply after the Federal Reserve signaled "
        "higher interest rates.",
        "tech.stock↓[sharp]←ORG=Fed.Reserve: rate.int↑[T+1]",
    ),

    # --- Business / financial statements (23-32) ---
    (
        "Apple reported quarterly revenue of 90 billion dollars, "
        "exceeding analyst expectations by 5 percent.",
        "[T-1] ORG=Apple→revenue=NUM=$90B[quarterly]; analyst.exp↑NUM=5%",
    ),
    (
        "The merger between the two companies will create the largest "
        "telecommunications provider in the region.",
        "[T+1] co1;co2→merge→telco.largest[LOC=region]",
    ),
    (
        "Inflation rose to 8.5 percent, the highest rate in four decades.",
        "inflation↑NUM=8.5%[NUM=4dec.high]",
    ),
    (
        "The company cut its workforce by 15 percent to reduce operating costs.",
        "co→workforce↓NUM=15%: opex↓",
    ),
    (
        "Foreign direct investment in emerging markets declined "
        "significantly last year.",
        "[T-1] FDI[emerging.mkts]↓[significant]",
    ),
    (
        "The startup raised 50 million dollars in Series B funding "
        "led by Sequoia Capital.",
        "[T-1] startup→raise=NUM=$50M[SeriesB]←ORG=Sequoia",
    ),
    (
        "Supply chain disruptions caused a 20 percent increase in "
        "production costs.",
        "supply.chain.disrupt→prod.cost↑NUM=20%",
    ),
    (
        "The bank lowered its prime lending rate to stimulate "
        "economic growth.",
        "bank→rate.prime↓: econ.growth↑",
    ),
    (
        "Consumer confidence fell to its lowest point since the 2008 financial crisis.",
        "consumer.conf↓[low: DATE=2008.crisis]",
    ),
    (
        "The company's market capitalisation exceeded one trillion dollars "
        "for the first time.",
        "[T-1] co.mktcap↑NUM=$1T[first]",
    ),

    # --- Instructions / procedures (33-38) ---
    (
        "To install the software, download the installer, run it as administrator, "
        "and follow the on-screen prompts.",
        "install.sw: dl.installer→run[admin]→follow.prompts",
    ),
    (
        "Mix equal parts flour and water, then knead for ten minutes "
        "until smooth.",
        "flour;water→mix[equal]→knead[NUM=10min]→smooth",
    ),
    (
        "Back up your data before performing the system update "
        "to avoid data loss.",
        "backup.data[T-1 sys.update]: ¬data.loss",
    ),
    (
        "Apply the solution to the affected area twice daily for "
        "two weeks.",
        "apply.solution[affected.area]×NUM=2/day[NUM=2wk]",
    ),
    (
        "Restart the server after making configuration changes "
        "for settings to take effect.",
        "config.change→restart.server: settings.active",
    ),
    (
        "Wash hands thoroughly with soap and water for at least "
        "20 seconds before preparing food.",
        "wash.hands[soap;water;NUM=20s]→food.prep",
    ),

    # --- Causal chains (39-44) ---
    (
        "Rising sea levels are causing coastal erosion, which threatens "
        "infrastructure in low-lying areas.",
        "sea.lvl↑→coastal.erosion: infra.threat[low.area]",
    ),
    (
        "Deforestation reduces biodiversity and accelerates climate change "
        "by releasing stored carbon.",
        "deforest→biodiv↓; climate.change↑: carbon.release",
    ),
    (
        "Stress triggers the release of cortisol, which suppresses the "
        "immune system over time.",
        "stress→cortisol↑: immune↓[time]",
    ),
    (
        "The subsidy reduction caused fuel prices to spike, leading to "
        "widespread protests.",
        "subsidy↓→fuel.price↑→protest.mass",
    ),
    (
        "Antibiotic overuse leads to resistance, which renders treatments "
        "ineffective.",
        "antibiotic.overuse→resist: treat.ineffective",
    ),
    (
        "Poor nutrition in early childhood causes developmental delays that "
        "persist into adulthood.",
        "nutrition.poor[childhood]→dev.delay→persist[adult]",
    ),

    # --- Comparative statements (45-50) ---
    (
        "Electric vehicles are approximately three times more efficient than "
        "internal combustion engine cars.",
        "EV≈NUM=3x.efficient~ICE.car",
    ),
    (
        "The new drug is more effective but has more side effects than "
        "the existing treatment.",
        "drug.new↑effective~↑side.effects[vs treat.exist]",
    ),
    (
        "Urban areas have higher rates of pollution but better access to "
        "healthcare compared to rural areas.",
        "LOC=urban: pollution↑~healthcare↑[vs LOC=rural]",
    ),
    (
        "This year's harvest was 20 percent larger than last year due to "
        "improved irrigation.",
        "[T0] harvest↑NUM=20%[vs T-1]: irrigation↑",
    ),
    (
        "The eastern region recovered faster than the western region "
        "following the economic downturn.",
        "[T-1] LOC=east.region→recover.fast~LOC=west[econ.down]",
    ),
    (
        "Renewable energy costs have fallen below fossil fuel costs for "
        "the first time in history.",
        "[T-1] renew.energy.cost↓←fossil.cost[first: history]",
    ),
]


if __name__ == "__main__":
    print(f"Total samples: {len(SAMPLES)}")
    for i, (eng, ss) in enumerate(SAMPLES[:3], 1):
        print(f"\n[{i}] English:   {eng}")
        print(f"    SemScript: {ss}")
