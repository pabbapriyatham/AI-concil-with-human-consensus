// Question categories and suggestions. See docs/research/QUESTION_SUGGESTIONS.md for sources.
// To add a question, put a line in a topic. To add many at once, add a term to a pattern group:
// every term is combined with every question, and "{x}" is replaced by the term.
// `keywords` are extra words people may type that do not appear in the question itself.

export const QUESTION_BANK = [
  {
    id: 'medical', label: 'Doctor', keywords: 'medical medicine clinical clinician patient disease health hospital physician', professional: true,
    topics: {
      'Heart and circulation': { keywords: 'cardiology cardiac', questions: [
        'What is the first-line treatment for high blood pressure in adults without other conditions?',
        'Which tests are indicated for an adult with new chest pain?',
        'When is anticoagulation recommended for atrial fibrillation?',
      ] },
      'Diabetes and hormones': { keywords: 'endocrinology sugar glucose insulin', questions: [
        'What HbA1c threshold is used to diagnose type 2 diabetes?',
        'When should insulin be started in type 2 diabetes?',
        'Which blood tests are used to diagnose an underactive thyroid?',
      ] },
      'Infections': { keywords: 'antibiotic virus bacteria fever', questions: [
        'When are antibiotics appropriate for a sore throat?',
        'What are the early warning signs of sepsis in adults?',
        'How long should antibiotics be taken for an uncomplicated urinary tract infection?',
      ] },
      'Children': { keywords: 'paediatrics pediatrics child baby infant kid', questions: [
        'When does a fever in a baby need urgent medical assessment?',
        'How is dehydration assessed in young children?',
      ] },
      'Pregnancy': { keywords: 'obstetrics pregnant maternity', questions: [
        'Which common pain relievers are considered safe during pregnancy?',
        'What are the warning signs of pre-eclampsia?',
      ] },
      'Screening and prevention': { keywords: 'cancer vaccine checkup test', questions: [
        'At what age is bowel cancer screening recommended, and how do guidelines differ?',
        'Which vaccines are recommended for adults over 65?',
      ] },
      'Emergency': { keywords: 'urgent first aid ambulance', questions: [
        'What are the signs of a stroke, and why does treatment time matter?',
        'What is the first-line treatment for anaphylaxis?',
      ] },
    },
    patterns: [
      { topic: 'Conditions', keywords: 'treat treatment therapy drug medicine cure diagnose symptoms illness', terms: [
        'asthma', 'COPD', 'pneumonia', 'migraine', 'epilepsy', 'heart failure', 'atrial fibrillation', 'type 2 diabetes', 'hypothyroidism',
        'osteoarthritis', 'rheumatoid arthritis', 'osteoporosis', 'gout', 'eczema', 'psoriasis', 'acid reflux', 'irritable bowel syndrome',
        'coeliac disease', 'chronic kidney disease', 'iron deficiency anaemia', 'deep vein thrombosis', "Parkinson's disease", 'sleep apnoea',
      ], questions: [
        'What is the first-line drug treatment for {x} in adults?',
        'Which tests confirm a diagnosis of {x}?',
        'How should {x} be managed over the long term?',
      ] },
      { topic: 'Symptoms', keywords: 'pain sign cause diagnose why', terms: [
        'chest pain', 'shortness of breath', 'headache', 'dizziness', 'abdominal pain', 'back pain', 'persistent cough', 'fatigue',
        'unexplained weight loss', 'palpitations', 'joint pain', 'leg swelling', 'blood in the urine', 'numbness in the hands',
      ], questions: [
        'What are the common causes of {x} in adults?',
        'Which warning signs with {x} need urgent assessment?',
        'Which tests are indicated for an adult with {x}?',
      ] },
      { topic: 'Medicines', keywords: 'drug medication pill tablet dosage safety', terms: [
        'paracetamol', 'ibuprofen', 'aspirin', 'metformin', 'amoxicillin', 'atorvastatin', 'amlodipine', 'omeprazole', 'warfarin', 'levothyroxine', 'prednisolone',
      ], questions: [
        'What is the usual adult dose of {x}?',
        'What side effects can {x} cause?',
        'Which drugs interact with {x}?',
      ] },
    ],
  },
  {
    id: 'cyber', label: 'Cyber security', keywords: 'cybersecurity cyber security hacker hacking hacked attack infosec protection', professional: false,
    topics: {
      'Governance and risk': { keywords: 'govern policy strategy nist', questions: [
        'How often should a growing company review its cyber security strategy?',
        'What should an acceptable use policy for work and personal devices cover?',
        'How do ISO 27001 and the NIST Cybersecurity Framework differ?',
      ] },
      'Assets and access': { keywords: 'identify protect password identity login permission', questions: [
        'How should a small business identify its most critical assets to protect?',
        'Is regular forced password expiry still recommended?',
        'How should access be removed when an employee leaves?',
      ] },
      'Detection and monitoring': { keywords: 'detect siem logs alert soc', questions: [
        'Which security logs should a small company monitor first?',
        'What is the difference between EDR, XDR and SIEM?',
      ] },
      'Incident response': { keywords: 'respond recover breach emergency hacked', questions: [
        'What should a cyber incident response plan contain?',
        'Who must be notified after a personal data breach in the EU, and how quickly?',
        'How can systems be restored without reintroducing the vulnerability?',
      ] },
      'Cloud and network': { keywords: 'aws azure firewall vpn wifi server', questions: [
        'What are the most common cloud security misconfigurations?',
        'Does zero trust replace a VPN?',
      ] },
      'Application security': { keywords: 'owasp web api code developer', questions: [
        'What are the most effective defences against SQL injection?',
        'How should API keys and secrets be stored?',
        'What is prompt injection, and how can an AI application limit it?',
      ] },
    },
    patterns: [
      { topic: 'Threats', keywords: 'attack hack hacked malware prevent stop defend threat', terms: [
        'a phishing attack', 'a ransomware attack', 'a data breach', 'a DDoS attack', 'an insider threat', 'business email compromise',
        'a supply chain attack', 'credential stuffing', 'a stolen laptop', 'a deepfake voice scam',
      ], questions: [
        'What are the early signs of {x}?',
        'How can a small business reduce the risk of {x}?',
        'What are the first steps to take in response to {x}?',
      ] },
      { topic: 'Security controls', keywords: 'protect tool setup implement', terms: [
        'multi-factor authentication', 'passkeys', 'endpoint detection', 'network segmentation', 'offline backup', 'encryption at rest',
        'penetration testing', 'vulnerability scanning', 'security awareness training', 'a password manager',
      ], questions: [
        'What does {x} protect against, and what does it miss?',
        'How should a small company introduce {x}?',
      ] },
    ],
  },
  {
    id: 'mental', label: 'Mental health', keywords: 'psychology psychologist psychiatry therapist wellbeing mind', professional: true,
    topics: {
      'Anxiety and mood': { keywords: 'depression anxious sad panic worry', questions: [
        'How do therapy and medication compare for moderate depression?',
        'What is the evidence for cognitive behavioural therapy in anxiety disorders?',
        'How is normal worry distinguished from generalised anxiety disorder?',
      ] },
      'Sleep and stress': { keywords: 'insomnia burnout tired', questions: [
        'What is the recommended first treatment for chronic insomnia?',
        'How is burnout distinguished from depression?',
      ] },
      'Attention and development': { keywords: 'adhd autism focus', questions: [
        'How is ADHD diagnosed in adults?',
        'Which treatments for adult ADHD have the strongest evidence?',
      ] },
    },
  },
  {
    id: 'nutrition', label: 'Nutrition and fitness', keywords: 'diet food exercise sport gym weight healthy', professional: true,
    topics: {
      'Diet': { keywords: 'eat eating nutrition meal', questions: [
        'How much protein does a healthy adult need per day?',
        'Is intermittent fasting more effective than ordinary calorie restriction?',
        'What is the evidence that a Mediterranean diet lowers heart disease risk?',
      ] },
      'Supplements': { keywords: 'vitamin mineral pill', questions: [
        'Who benefits from taking vitamin D supplements?',
        'Is creatine safe for long-term use in healthy adults?',
      ] },
      'Exercise': { keywords: 'training workout muscle running', questions: [
        'How much weekly exercise is recommended for adults?',
        'How often should each muscle group be trained to gain strength?',
      ] },
    },
  },
  {
    id: 'software', label: 'Software', keywords: 'programming coding code developer engineer app website computer it', professional: false,
    topics: {
      'Architecture': { keywords: 'design system backend microservice', questions: [
        'When do microservices make more sense than a single application?',
        'How do REST and GraphQL compare for a public API?',
        'What are the trade-offs between server-side and client-side rendering?',
      ] },
      'Databases': { keywords: 'sql storage data postgres', questions: [
        'When should a project choose PostgreSQL over MongoDB?',
        'When does adding a database index make performance worse?',
      ] },
      'Quality and delivery': { keywords: 'test testing bug devops deploy ci', questions: [
        'How much automated test coverage is enough before a release?',
        'What is the difference between continuous delivery and continuous deployment?',
        'What should a code review check first?',
      ] },
      'Tools and languages': { keywords: 'python javascript java rust framework react', questions: [
        'How do Python and JavaScript compare for building a web backend?',
        'When is TypeScript worth adopting over JavaScript?',
      ] },
    },
  },
  {
    id: 'ai', label: 'AI and data', keywords: 'artificial intelligence machine learning ml llm model chatbot science analytics', professional: false,
    topics: {
      'Language models': { keywords: 'gpt claude gemini chatgpt hallucination rag', questions: [
        'How can hallucinations in language models be detected and reduced?',
        'When is retrieval-augmented generation better than fine-tuning?',
        'Do several AI models agreeing make an answer more reliable?',
      ] },
      'Evaluation': { keywords: 'accuracy metric benchmark test', questions: [
        'How should confidence scores from a model be calibrated?',
        'When is accuracy a misleading metric for a classifier?',
        'How can data leakage invalidate a model evaluation?',
      ] },
      'Statistics': { keywords: 'math probability sample analysis', questions: [
        'What does a p-value tell you, and what does it not tell you?',
        'How is the sample size for an A/B test calculated?',
      ] },
      'Responsible AI': { keywords: 'ethics bias fairness human', questions: [
        'When should a human review an AI-generated decision?',
        'How can bias be measured in a hiring algorithm?',
      ] },
    },
  },
  {
    id: 'privacy', label: 'Privacy and compliance', keywords: 'gdpr regulation regulatory data protection audit rgpd legal', professional: true,
    topics: {
      'Personal data': { keywords: 'consent cookies customer information', questions: [
        'When is consent required to process personal data under the GDPR?',
        'What is the difference between anonymised and pseudonymised data?',
        'When is a data protection impact assessment mandatory?',
        'How long can a company keep customer data under the GDPR?',
      ] },
      'AI regulation': { keywords: 'artificial intelligence act europe eu law', questions: [
        'Which AI systems count as high-risk under the EU AI Act?',
        'When do the high-risk obligations of the EU AI Act apply?',
      ] },
      'Security regulation': { keywords: 'nis2 dora cyber', questions: [
        'Which organisations fall within the scope of the NIS2 Directive?',
        'What incident reporting deadlines does the NIS2 Directive set?',
      ] },
    },
  },
  {
    id: 'legal', label: 'Law', keywords: 'legal lawyer attorney court rights contract justice', professional: true,
    topics: {
      'Consumer and debt': { keywords: 'refund buy purchase money owe', questions: [
        'What rights do EU consumers have to return an online purchase?',
        'What can a debt collector legally do to recover a debt in France?',
      ] },
      'Housing': { keywords: 'rent tenant landlord apartment deposit eviction', questions: [
        'When can a landlord legally keep a rental deposit in France?',
        'What notice must a landlord give to end a residential lease in France?',
      ] },
      'Work': { keywords: 'employment job dismissal fired employee', questions: [
        'What makes an employee dismissal unfair under French law?',
        'When is a non-compete clause enforceable in France?',
      ] },
      'Contracts and ownership': { keywords: 'agreement copyright patent intellectual property', questions: [
        'What makes a verbal agreement legally binding?',
        'Who owns the copyright in AI-generated content?',
        'What is the difference between a patent, a trademark and copyright?',
      ] },
    },
  },
  {
    id: 'finance', label: 'Finance', keywords: 'money bank invest investment economics accounting financial tax', professional: true,
    topics: {
      'Personal finance': { keywords: 'save saving loan mortgage budget pension', questions: [
        'How do fixed-rate and variable-rate mortgages compare?',
        'How large should a household emergency fund be?',
      ] },
      'Investing': { keywords: 'stock shares etf crypto portfolio', questions: [
        'Do actively managed funds outperform index funds over the long term?',
        'How does diversification reduce portfolio risk?',
      ] },
      'Company finance': { keywords: 'accounting cash profit valuation startup', questions: [
        'What is the difference between profit and cash flow?',
        'Which methods are used to value an early-stage startup?',
        'What are the warning signs of a company running out of cash?',
      ] },
      'Economy': { keywords: 'economics inflation interest central bank', questions: [
        'How do interest rate increases reduce inflation?',
        'What is the difference between nominal and real GDP?',
      ] },
    },
  },
  {
    id: 'strategy', label: 'Business strategy', keywords: 'company management startup decision entrepreneur consulting', professional: false,
    topics: {
      'Decisions': { keywords: 'choose compare risk', questions: [
        'Should a small company build or buy its software?',
        'What criteria should be used to choose a technology supplier?',
        'How should uncertainty be included in a business case?',
      ] },
      'Growth': { keywords: 'market expand expansion scale', questions: [
        'What evidence shows that a product has reached market fit?',
        'What are the main risks of entering a new country too early?',
      ] },
      'Change': { keywords: 'transformation digital project', questions: [
        'Why do digital transformation projects fail?',
        'How should the return on an AI project be measured?',
      ] },
    },
  },
  {
    id: 'marketing', label: 'Marketing and sales', keywords: 'advertising customer brand social media seo sell', professional: false,
    topics: {
      'Customers': { keywords: 'retention churn price pricing', questions: [
        'Is it cheaper to keep a customer than to win a new one?',
        'How should a new subscription product be priced?',
      ] },
      'Channels': { keywords: 'email ads google instagram linkedin', questions: [
        'How do search ads and social media ads compare for a new business?',
        'Which metrics show whether a marketing campaign worked?',
      ] },
    },
  },
  {
    id: 'hr', label: 'People and HR', keywords: 'human resources hiring recruitment employee team manager career job', professional: false,
    topics: {
      'Hiring': { keywords: 'interview cv resume candidate recruit internship', questions: [
        'Are structured interviews better at predicting job performance than unstructured ones?',
        'How can a hiring process reduce bias?',
      ] },
      'Teams': { keywords: 'remote work performance motivation', questions: [
        'Does remote work increase or reduce productivity?',
        'Does a four-day week affect company productivity?',
      ] },
    },
  },
  {
    id: 'operations', label: 'Operations and supply chain', keywords: 'logistics manufacturing factory industry stock production quality', professional: false,
    topics: {
      'Supply chain': { keywords: 'supplier shipping delivery inventory warehouse', questions: [
        'How do just-in-time and safety-stock approaches compare when supply is uncertain?',
        'How can a company reduce its dependence on a single supplier?',
      ] },
      'Industrial quality': { keywords: 'maintenance machine defect lean', questions: [
        'When does predictive maintenance pay off compared with scheduled maintenance?',
        'What are the main methods for finding the root cause of a defect?',
      ] },
    },
  },
  {
    id: 'education', label: 'Education', keywords: 'school university student teacher study learning exam course', professional: false,
    topics: {
      'Studying': { keywords: 'memory revision exam learn', questions: [
        'Is spaced repetition more effective than rereading?',
        'Do learning styles improve how well students learn?',
      ] },
      'Teaching': { keywords: 'class classroom ai chatgpt homework', questions: [
        'Does smaller class size improve student results?',
        'How reliable are tools that detect AI-written text?',
      ] },
    },
  },
  {
    id: 'science', label: 'Science and engineering', keywords: 'physics chemistry biology space engineering research', professional: false,
    topics: {
      'Physics and space': { keywords: 'universe planet star quantum', questions: [
        'What is the evidence for dark matter?',
        'What can quantum computers do better than ordinary computers?',
      ] },
      'Life sciences': { keywords: 'gene dna cell evolution', questions: [
        'How does CRISPR gene editing work, and what are its risks?',
        'How does antibiotic resistance develop?',
      ] },
      'Engineering': { keywords: 'material battery bridge structure', questions: [
        'How do lithium-ion and solid-state batteries compare?',
        'Why do metal structures fail from fatigue below their rated strength?',
      ] },
    },
  },
  {
    id: 'climate', label: 'Climate and energy', keywords: 'environment sustainability carbon green electricity', professional: false,
    topics: {
      'Energy': { keywords: 'solar wind nuclear power car', questions: [
        'How do the lifetime emissions of nuclear, wind and solar power compare?',
        'Do electric cars have lower lifetime emissions than petrol cars?',
        'Are heat pumps efficient in cold climates?',
      ] },
      'Climate': { keywords: 'warming temperature co2', questions: [
        'How much has the global average temperature risen since pre-industrial times?',
        'What is the difference between carbon neutral and net zero?',
      ] },
    },
  },
  {
    id: 'facts', label: 'History and facts', keywords: 'general knowledge history geography culture', professional: false,
    topics: {
      'Landmarks': { keywords: 'monument paris tourism', questions: [
        'When was the Eiffel Tower completed, and where is it located?',
        'How tall is Mount Everest, and why do measurements differ?',
      ] },
      'History': { keywords: 'war past empire', questions: [
        'What were the main causes of the First World War?',
        'When did the Roman Empire end, and why do historians disagree?',
      ] },
    },
  },
];
