"""The grahas in the twelve signs, and what each is to each Lagna, from the Navgraha Astrology course (added 26 Dec 2026
on the owner's request).

  READINGS  (planet or Lagna, rashi, theme, strengths, take care, best use, source): the Lagna and the nine grahas in each
            sign, from Pre-reads 2. The pre-reads give no "best use" for the grahas in Vrishaba: those cells are blank.
  ROLES     (lagna, planet, role, source): the seven grahas as helpful, mixed or difficult for each Lagna, exactly as the
            table of Pre-reads 1 sorts them (its Benefic, Conditional and Malefic). It leaves out Rahu and Ketu.

Written in our own words, as possibilities to weigh with the whole chart, not predictions. Nothing here is from Shanthi
Madam's classes. apply_teacher_slides.apply_navgraha_signs() adds both tables to session23_rules.json.
"""

GRAHAS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]

# rashi: (pages of Pre-reads 2, the Lagna's row, then the nine grahas in order): theme | strengths | take care | best use
_SIGNS = {
    "Mesha": ("10–11", """
Starting things: courage and the wish to go first | Confidence, boldness and quick action | Impatience and a quarrelsome streak | Courage with discipline and without ego
A strong will and a wish to lead | Confidence, authority and leading from the front | Pride, or little patience with teamwork | Lead bravely, with responsibility and humility
A quick mind that wants to act on what it feels | Bravery and fast recovery from setbacks | Changing moods, hasty words and quick anger | Pause between feeling and acting; keep moving, with clear goals
Drive and courage at their fullest | Decisive action, physical or technical energy, a protective nature | Haste, aggression and needless conflict | Train the courage: skill, practice and service
Fast thinking and direct speech | Quick learning, enterprise and bold communication | Bluntness, arguing, or listening too little | Strategy and persuasion, softened by tact
Confident beliefs put into action | Principled initiative; guiding others by example | Overconfidence, or preaching one's own way | Ethical leadership, coaching and new ventures in teaching
Bold affection that enjoys the pursuit | Charm with initiative, and creative courage | Impatience in love, and spending on impulse | Learn cooperation while staying independent
Speed and patience pulling against each other | Resilience, and with maturity steady leadership under pressure | Frustration with delay, clashes with authority, tiring oneself out | Slow, methodical work that builds endurance
A strong hunger to win and stand out | Daring, innovation and drive | Reckless choices, or treating everything as a contest | Planned, ethical ambition; weigh Mars first
Instinctive independence, with some detachment | Sharp instincts and the nerve to cut through fear | Isolation and sudden breaks | Self-mastery and purposeful action; weigh Mars first
"""),
    "Vrishaba": ("12–13", """
Stability, value, nourishment and comfort | Patience, loyalty and the ability to build | Possessiveness, stubbornness or inertia | Enjoy without clinging; build honestly
Identity tied to security and stability | Steady, practical authority and endurance | Attaching one's worth to status or wealth | 
An even, nourishing and calm mind | Steadiness, pleasant speech and caring that lasts | Clinging to comfort; finding it hard to let go | 
Slow, persistent effort towards a goal | Stamina and the ability to build assets | Stored-up anger and stubborn disputes | 
Practical thinking and measured speech | A head for trade and money, a persuasive voice, realistic plans | Weighing everything as a transaction, or choosing comfort | 
Growth through resources and sound values | Generosity, and steady prosperity when disciplined | Indulgence, or too much optimism about money | 
Love of beauty, art, comfort and company | Charm, refined taste and stable bonds | Possessiveness; choosing ease over growth | 
Disciplined building of long-term security | Patience, consistency and sustained work | Fear of insecurity; putting off enjoyment until all is perfect | 
A strong wish for wealth, comfort and status | Drive for worldly success and clever use of resources | Greed, excess, or compromising one's values | 
Detachment from comfort and possessions | Simplicity and values that look beyond luxury | Unsettled finances or bonds; giving up comfort too quickly | 
"""),
    "Mithuna": ("14–15", """
Learning, speech, trade and curiosity | A sharp, versatile mind | A scattered mind and inconsistency | Truth and focus in what one says
Identity that shines through intellect and speech | Quick grasp, persuasion and handling several roles | Arguing from ego, or jumping between goals | Settle on a clear message and stay with it
Feelings that move through thought and talk | Humour, sociability and adaptability | Overthinking and nervousness from too much input | Grounding routines and mindful speech
Energy that goes into debate, strategy and many tasks | A tactical mind and quick decisions | Quarrels in words; doing too much at once | Put the energy into one disciplined skill
Language, logic and trade at their ease | Communication, business sense, teaching and adaptability | Cleverness without depth, or used to mislead | Master one core skill, and speak ethically
Wisdom expressed through facts and discussion | Broad learning and teaching ability | Knowing much but practising little | Turn knowledge into practice; do not debate for ego
Affection through conversation and shared interests | Charm, social ease and artful expression | Restlessness in love, or keeping it shallow | Choose quality over variety; speak maturely
A serious approach to learning and speech | Mastering complex skills with time; orderly writing | Fear of speaking, rigid ideas or gloomy thoughts | Steady study and long projects
Fascination with information, media and influence | Unusual ideas and a quick rise through communication | Gossip, anxiety, or bending facts for attention | Check the facts and speak with a purpose
Detachment from small talk; an inward, cutting mind | Research, and seeing through noise | Neglecting to communicate; sudden breaks with contacts | Discern without becoming isolated or cynical
"""),
    "Karkataka": ("15–16", """
Care, home, protection and feeling | Compassion and support for others | Decisions led by mood, or dependence | Emotional maturity: protect without fear
A protective identity centred on the family | Loyalty, and guiding others with feeling | Sensitivity to criticism; leading by mood | Lead consistently rather than reacting
Deep feeling and strong bonds, at ease in its own sign | A nurturing presence, intuition, memory and love of home | Dependence, shifting moods and holding on to the past | Healthy boundaries and care for oneself
Action driven by feeling | With maturity, courage in protecting the family | Frustration, tension at home, or indirect anger | Steady the feelings first; give the energy a physical outlet
Intuitive thinking that works through memory | Counselling, storytelling and listening with empathy | Taking things personally; unclear logic under stress | Balance feeling with fact; write thoughts down
Wisdom that nurtures and protects | Kindness, and the ability to teach and support | Overprotecting, or rescuing others at one's own cost | Compassion with wise limits
Loyal, home-loving affection | Devotion, warmth and a peaceful home | Clinging, or expecting too much | Find security within; love without controlling
Duty towards the family, taken seriously | Endurance, and a stable home built over time | Heaviness, or fear of showing feeling | Build trust slowly and work on oneself
A strong need to belong and to be valued for caring | Public appeal and a feel for what people want | Using emotion to control; not feeling quite secure | Develop security from within
Detachment from emotional drama; a private heart | Sensitivity, intuition and the ability to withdraw and recover | Feeling apart from home; needs left unsaid | Say what one feels instead of disappearing
"""),
    "Simha": ("17–18", """
Leadership, creativity and the wish to shine | Noble, confident leadership | Pride and dominance | Lead as service, without needing applause
Natural leadership and dignity, strong in its own sign | Presence, ambition and a clear identity | Inflated ego; difficulty admitting mistakes | Treat leading as a responsibility, not a right
Feelings that look for recognition | Warmth, generosity and proud loyalty | Dramatic moods when ignored | Build self-worth within; give without asking for applause
Heroic action and a strong will to win | Courage, and leadership in a contest | Battles for dominance; risks taken out of pride | Disciplined bravery in leading or performing
Confident, commanding speech | Public speaking, management and storytelling | Fixed opinions; talking at people | Practise listening; influence ethically
The teacher who leads | Noble principles, mentoring and generosity | Moral superiority | Humility: teach by example rather than sermon
Romantic, proud and expressive love | Creativity, performance and warmth | Ego in relationships; expecting constant attention | Balance romance with equal partnership
Lessons about authority and recognition | Disciplined leadership and respect earned slowly | Fear of being seen; heavy responsibilities | Steady work, skill and integrity
Hunger for the spotlight and for power | Ambition and influence over many | Preoccupation with self, or misuse of authority | Lead ethically and seek purpose, not only applause
Little interest in fame; a quiet dignity | Calm confidence, and leading without craving attention | Avoiding leadership; feeling unseen yet not wanting to be seen | Lead quietly when needed
"""),
    "Kanya": ("18–19", """
Analysis, service and refinement | Precision, and the ability to put things right | Perfectionism, worry and criticism | Improve things without harshness
Identity through competence and usefulness | Practical leadership and a strong work ethic | Needing to be perfect or needed; self-criticism | Lead by improving systems, not by judging
Comfort in order and routine | Care shown through practical service and detail | Anxiety and overthinking | Grounding habits; accept good enough
Precise, technical action | Engineering, repair and problem-solving | Irritation and nitpicking | Master a skill, and correct others gently
Analysis, logic and language at their strongest | A sharp intellect for data, accounts, writing and diagnosis | Over-analysis, worry or too much doubt | Balance analysis with intuition and trust
Wisdom made practical through service | Sound advice on work and an ethical daily life | Moralising about habits and methods | Teach with compassion, not criticism
Measured, analytical affection | With maturity, refined taste and devotion through service | Fault-finding and dissatisfaction in love | Practise appreciation; soften the standards
Disciplined routine and serious work | Reliability, and long technical work | Overwork, rigidity and fear of mistakes | Sustainable routines and patience in learning
A drive to be perfect and productive | Strategy and strong problem-solving | Anxiety, compulsive work, or using details to manipulate | Ethical mastery, with mindfulness
Detachment from constant fixing; sharp discernment | Research, and simple habits | Refusing help; sudden breaks in routine | Stay humble; use discernment to serve
"""),
    "Tula": ("20–21", """
Balance, partnership, fairness and beauty | Fairness and refined skill with people | Indecision and pleasing others | Harmony with boundaries; fairness with courage
Identity that looks for harmony and may struggle to assert itself | Diplomatic leadership and working well with others | Low confidence, or too much compromise | Set clear boundaries; be fair without losing oneself
Comfort in company, peace and beauty | Charm, social awareness and tact with feelings | Moods that depend on the relationship; avoiding needed conflict | Be honest about feelings; find peace within
Energy spent on partnership and fairness | Strategy, and cooperating to win | Indirect anger behind politeness | State needs plainly and respectfully
Balanced thinking and persuasive speech | Mediation, negotiation and elegant expression | Overthinking choices; saying what people want to hear | Decide by principle; tell the truth kindly
Wisdom applied to justice and relationships | Counselling, fairness and guiding others to harmony | Idealism in love, or tolerating imbalance | Equal respect and clear standards
Charm, taste and partnership, strong in its own sign | Grace, artistic sense and popularity | Indecision; choosing pleasantness over truth | Choose depth over appearance; practise commitment
Responsibility in relationships and agreements | Lasting partnership, strong ethics and mature diplomacy | Heaviness in love; duty that feels cold | Build patiently and join structure with warmth
Hunger for relationships, status and connections | Public appeal, a sense of trends and negotiation | Preoccupation with image; unsteady commitment | Keep partnership ethical; do not use people as steps
Detachment from pleasing others | Clarity about fairness and balance | Withdrawing from relationships; tiring of compromise | Balance independence with cooperation
"""),
    "Vrischika": ("21–22", """
Intensity, secrecy, depth and resilience | Fearless depth, and renewal after a crisis | Control, jealousy and extremes | Turn desire and fear into strength and devotion
An intense, private and determined identity | Strong will, investigation and facing hard truths | Controlling behaviour, distrust, all or nothing | Lead with integrity; give the intensity a purpose
Deep emotion and a long memory | With maturity, intuition, endurance and the ability to heal | Turbulent feelings, fear and difficulty letting go | Inner work, and trust shared where it is safe
Strategic, focused and relentless action | Stamina, courage in a crisis and technical depth | Grudges, power struggles and intense anger | Protect, transform and build rather than dominate
A penetrating, selective mind | Research, psychology, strategy and hidden patterns | Suspicion or harsh words | Use truth with care; be open with those close
Wisdom through transformation | Deep insight, and guiding others through a crisis | Rigidity, secrecy or extremes of belief | Use knowledge to uplift, with humility
Intense, loyal and passionate love | Devotion, magnetism and deep bonds | Jealousy, possessiveness and fear of being left | Build trust slowly, with honesty and boundaries
Serious lessons about control, fear and change | Endurance and long research | Buried feelings, stress and difficulty trusting | Steady inner work; accept change
Fascination with secrets, power and the forbidden | Deep investigation without fear | Manipulation, or suspicion of others | Strict ethics; turn the fascination into research or healing
Detachment from the superficial; spiritual depth | Strong intuition and transforming insight | Isolation, coldness and sudden breaks | Compassionate detachment; use the depth to help
"""),
    "Dhanur": ("23–24", """
Dharma, wisdom, teaching and travel | Optimism and good guidance | Dogma, or arrogance about one's beliefs | Live the truth, and stay humble in knowledge
Identity in line with truth and a mission | Moral leadership, inspiration and mentoring | Self-righteousness; needing to be right | Live the values one teaches
A need for freedom, meaning and growth | Cheerfulness, generosity and resilience | Restlessness, bluntness, avoiding commitment | Keep a guiding belief and stay present
Heroic action for a goal or a belief | Courage, outdoor energy and a sense of purpose | Reckless risks; anger over ideas | Discipline the fire; act for dharma, not ego
Big-picture thinking and direct speech | Teaching, writing and strategy with vision | Exaggeration and missed details | Check facts; be precise and stay hopeful
Wisdom, protection and guidance, strong in its own sign | Sound morals, learning and teaching | Overconfidence and complacency | Keep learning; join good fortune to service
Idealistic love drawn to growth and shared beliefs | Cheerful relationships and shared journeys | Fear of being tied down; idealising partners | Balance freedom with commitment in daily life
Serious learning and responsibility towards truth | Long study, mature ethics and steady teaching | Gloom about beliefs; delay in study or travel | Steady practice; let faith grow from experience
Hunger to be known as a teacher or believer | Wide influence and unconventional ideas | Hypocrisy, or bending truth for effect | Strict integrity; test beliefs in real life
Detachment from formal religion; an inward search | Spiritual insight and discernment in philosophy | Refusing guidance; feeling beyond rules too early | Humility; bring wisdom into daily duties
"""),
    "Makara": ("24–25", """
Structure, duty, ambition and responsibility | Endurance and mastery | Coldness, overwork and fixation on status | Integrity in responsibility; think long term
Identity through responsibility and earned achievement | Practical, reliable leadership | A workaholic streak, rigidity, difficulty showing warmth | Balance ambition with humanity
Contained feelings; security from competence | Maturity, endurance and emotional responsibility | Loneliness, or fear of showing feeling | Make room for feelings; build trust sincerely
Disciplined action at its peak | Strategy, stamina, building and effective execution | Harshness, control and impatience with weak systems | Build constructively; lead without crushing others
Structured thinking and practical speech | Planning, management and realistic judgment | Pessimism, or too much caution in speech | Join realism with creativity
Wisdom tested by practical demands | With maturity, grounded ethics and realistic guidance | Lost optimism; principles traded for success | Keep dharma within ambition; seek mentors
Serious, loyal, committed love | Stable relationships, practical care and patient saving | Reserve; bonds that feel like a transaction | Show warmth on purpose; keep romance beside duty
Discipline, patience and authority, strong in its own sign | Mastery through effort, and strong boundaries | Heaviness, self-criticism and fear of slowing down | Pace oneself; let success be sustainable
Intense ambition for status through systems | Strategic climbing and worldly potential | Ruthlessness, or bending rules for titles | Keep ethics; build a legacy, not only power
Detachment from status and worldly climbing | Simplicity, and work without needing credit | Low motivation or sudden quitting | Join work to a purpose; serve consistently
"""),
    "Kumbha": ("26–27", """
Society, systems, networks and reform | Progressive thinking in service of the many | Detachment and rigid ideas | Serve the collective with heart
Identity in line with principles and causes | Fairness, objectivity and influence in groups | Clashes with authority; seeming distant | Serve a mission and stay warm
Security in freedom, friendship and shared ideals | Social awareness, and calm in a crisis | Emotional distance; moods tied to acceptance | Be present; keep close bonds beside big causes
Innovative, group-minded action | Courage to challenge outdated systems; technical reform | Sudden rebellion or conflict with teams | Constructive reform and collaboration
Forward-looking, systematic thinking | Technology, research, analysis and networks | Coldness, contrariness or too much theory | Connect ideas to real people; speak simply
Humanitarian wisdom concerned with society | Inclusive thinking and teaching groups | Idealism without a practical plan | Compassion with workable plans
Friendly, equal and free affection | Friendship within love, and open-mindedness | Distance, or bonds that lack stability | Stay independent without avoiding commitment
System-building and disciplined service, strong in its own sign | Work in large organisations and patient progress | Heaviness, loneliness and rigid thinking | Contribute steadily; build networks ethically
A drive to influence groups, trends and technology | Wide networks, innovation and spreading ideas | Treating people as numbers; chasing popularity | Use influence responsibly, for a higher cause
Detachment from crowds and approval | Seeing beyond trends; strong discernment | Isolation and mistrust of community | Stay connected while remaining unattached
"""),
    "Meena": ("27–28", """
Compassion, imagination and the pull towards moksha | Devotion and healing compassion | Escapism and weak boundaries | Surrender with discernment; devotion with clarity
A compassionate, idealistic, spiritual identity | Creativity, empathy and gentle authority | Unclear direction; escaping under pressure | Anchor ideals in service and steady routine
Very sensitive feelings that absorb the surroundings | Compassion, imagination and intuition | Drifting moods, overwhelm and blurred boundaries | Grounding habits, calm surroundings, clear boundaries
Action guided by feeling and imagination | Selfless service, creative drive and spiritual courage | Low assertiveness, indirect anger, uneven effort | Set clear goals; practise directness
Intuitive, symbolic thinking | With maturity, poetic speech and imaginative stories | Confusion, forgetfulness and being easily misled | Write things down, check facts, use structure
Faith, compassion and wisdom, strong in its own sign | Spiritual growth, good counsel and charity | Too much idealism or sacrifice; naivety | Join compassion with discernment
Unconditional, artistic, devotional love | Romance, compassion, artistic talent and forgiveness | Idealising partners, rescuing, weak boundaries | Love with clarity and self-respect
Discipline applied to spiritual and inner life | Patient devotion, regular practice and enduring service | Heaviness, loneliness, carrying others' burdens | Boundaries in service; slow, steady practice
A craving for mystical or limitless experience | Spiritual curiosity, imagination and care for outsiders | Escapism, self-deception and confusion about direction | Grounded spirituality; truth, routine and no shortcuts
Natural detachment and a strong pull towards moksha | Deep intuition, meditation and compassion without ego | Withdrawing, drifting, neglecting practical duties | Bring spirituality into daily responsibilities
"""),
}

# lagna: (page of Pre-reads 1, helpful, mixed, difficult) — its Benefic, Conditional, Malefic
_ROLES = {
    "Mesha": (21, "Sun Jupiter", "Mars Moon", "Mercury Venus Saturn"),
    "Vrishaba": (21, "Mercury Saturn", "Venus Sun", "Moon Mars Jupiter"),
    "Mithuna": (21, "Mercury", "Venus Saturn Moon", "Mars Jupiter Sun"),
    "Karkataka": (21, "Moon Mars", "Jupiter Sun", "Mercury Venus Saturn"),
    "Simha": (22, "Sun Mars", "Jupiter", "Moon Mercury Venus Saturn"),
    "Kanya": (22, "Mercury Venus", "Saturn", "Sun Moon Mars Jupiter"),
    "Tula": (22, "Saturn Mercury", "Venus Moon", "Sun Mars Jupiter"),
    "Vrischika": (22, "Jupiter Moon", "Mars Sun", "Mercury Venus Saturn"),
    "Dhanur": (22, "Jupiter Sun", "Mars Mercury", "Moon Venus Saturn"),
    "Makara": (22, "Saturn Venus", "Mercury", "Sun Moon Mars Jupiter"),
    "Kumbha": (23, "Venus", "Saturn Mercury", "Sun Moon Mars Jupiter"),
    "Meena": (23, "Jupiter Mars Moon", "Mercury", "Sun Venus Saturn"),
}
ROLE_NAMES = ["helpful", "mixed", "difficult"]


def _readings():
    out = []
    for rashi, (pages, text) in _SIGNS.items():
        for who, line in zip(["Lagna"] + GRAHAS, text.strip("\n").split("\n"), strict=True):
            theme, strengths, care, best = (x.strip() for x in line.split("|"))
            src = f"Navgraha Astrology · Pre-reads 2, pp.{'4–5, ' if who == 'Lagna' else ''}{pages}"
            out.append((who, rashi, theme, strengths, care, best, src))
    return out


def _roles():
    out = []
    for lagna, (page, *groups) in _ROLES.items():
        role = {p: name for name, g in zip(ROLE_NAMES, groups) for p in g.split()}
        out += [(lagna, p, role[p], f"Navgraha Astrology · Pre-reads 1, p.{page}") for p in GRAHAS[:7]]
    return out


READINGS = _readings()
ROLES = _roles()
