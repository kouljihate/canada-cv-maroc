# -*- coding: utf-8 -*-
"""All copy for the Canada CV Maroc toolkit.

Rules kept in this file:
- Client-facing texts (ads, WhatsApp) are in Moroccan Darija.
- CV and cover letter are in French.
- Never promise a visa, a work contract or a job.

Personalization (edit these lines only):
- BRAND_NAME: working page name (no page exists yet).
- WHATSAPP_NUMBER: your WhatsApp number in international format.
- PAYMENT_METHODS: your real RIB / Cash Plus / WafaCash / Orange Money details.
"""

VERSION = "1.7.0"

# ---------------------------------------------------------------------------
# 0. PROFILE (edit here to change the whole app)
# ---------------------------------------------------------------------------

BRAND_NAME = "Canada CV Maroc"

# NOTE: this number has 7 digits after +212. A Moroccan mobile number has
# 9 digits (e.g. +212 7 12 34 56 78). Add the 2 missing digits here.
WHATSAPP_NUMBER = "+212 7 996693"
WHATSAPP_DIGITS = "".join(c for c in WHATSAPP_NUMBER if c.isdigit())
WHATSAPP_LINK = f"https://wa.me/{WHATSAPP_DIGITS}"
NUMBER_IS_COMPLETE = len(WHATSAPP_DIGITS) == 12  # 212 + 9 digits

TARGET_AREA = "All Morocco — 18–35, men and women"
ADS_BUDGET = "100 DH in month 1"

PAYMENT_METHODS = {
    "CIH Bank": "[RIB CIH — 24 chiffres]",
    "Attijari": "[RIB ATTIJARI — 24 chiffres]",
    "Cash Plus": "[الاسم الكامل] — [رقم الهاتف]",
    "WafaCash": "[الاسم الكامل] — [رقم الهاتف]",
    "Orange Money": "[رقم Orange Money]",
}

PAYMENT_LINES = "\n".join(
    f"• {name}: {value}" for name, value in PAYMENT_METHODS.items()
)
PAYMENT_METHODS_SHORT = ", ".join(PAYMENT_METHODS)

# ---------------------------------------------------------------------------
# 1. BUSINESS PLAN
# ---------------------------------------------------------------------------

BUSINESS_PLAN = f"""# Business plan — CV canadien + envoi à 200 entreprises (Maroc → Canada)

## 1. Concept
{BRAND_NAME} aide les Marocains de 18 à 35 ans à présenter leur expérience au marché canadien.
Service 100 % en ligne, livré en moins de 24 heures :
1. CV canadien professionnel en français, format ATS (lisible par les logiciels de recrutement).
2. Lettre de motivation (lettre de présentation) en français.
3. Envoi du CV à plus de 200 entreprises canadiennes qui recrutent des travailleurs étrangers.

## 2. Positionnement
- Promesse claire : « Un CV canadien qui passe les filtres, envoyé à 200+ entreprises. »
- Ce que nous ne promettons jamais : visa, contrat de travail ou emploi garanti.
- Phrase officielle : « Nous envoyons votre CV à 200 entreprises et augmentons vos chances. »
- Marque de travail : « {BRAND_NAME} » (page Facebook gratuite à créer, pas encore de boutique).
- Cible : hommes et femmes de 18 à 35 ans — tout le Maroc, ville et campagne.
- Paiement partout au Maroc : virement CIH / Attijari, ou agents Cash Plus, WafaCash, Orange Money.
- Métiers prioritaires : construction, hôtellerie-restauration, conduite, santé (soins infirmiers), métiers généraux.

## 3. Offre et prix
| Pack | Prix | Contenu |
|---|---|---|
| Basic | 149 DH | CV canadien ATS en français (1 page) |
| Gold (best-seller) | 349 DH | CV ATS + Lettre de motivation + envoi à 200+ entreprises |
| VIP | 599 DH | Gold + suivi personnalisé + retouches 30 jours + préparation entretien |

- Paiement : {PAYMENT_METHODS_SHORT}.
- Livraison : moins de 24 heures après paiement + formulaire complet.
- WhatsApp : {WHATSAPP_NUMBER} (adresse du lien : {WHATSAPP_LINK}).

## 4. Économie de l'unité (cible)
- Panier moyen visé : 350 DH (majorité de Gold).
- Coût variable par commande : environ 20 DH (outils, communication) + frais de paiement.
- Budget pubs Facebook : {ADS_BUDGET}. Petit test pour apprendre, pas pour scaler.
- Le vrai moteur au départ : le gratuit. 1 publication par jour sur votre profil, les groupes Facebook de Marocains, et les vidéos des pubs.
- 100 DH de pub = environ 5 000 à 8 000 impressions, 80 à 160 clics, 20 à 40 conversations WhatsApp (2,5 à 5 DH par conversation).
- 20–30 % des conversations donnent une vente = 4 à 12 ventes Gold le premier mois.
- Objectif mois 1 : 10 à 20 ventes Gold = 3 490 à 6 980 DH de chiffre d'affaires.
- Seuil de rentabilité : 1 vente Gold (349 DH) couvre déjà les 100 DH de pub + les coûts.
- Ces chiffres sont des objectifs, pas des garanties.

## 5. Preuves (captures d'écran)
Pas de faux chiffres et pas de faux témoignages. Vous montrez des captures d'écran réelles :
1. Capture du CV livré (nom et téléphone du client cachés).
2. Capture du message WhatsApp de remerciement du client (numéro caché, avec son accord).
3. Capture du reçu de paiement (données personnelles cachées).
4. Avant / Après : ancien CV barré, nouveau CV ATS.
Tant que vous n'avez pas de client : montrez l'exemple de CV (Youssef, électricien, Agadir) et une capture de la lettre de motivation.

## 6. Tunnel de vente
Pub Facebook → clic WhatsApp → message « Canada » → 3 questions (métier, diplôme, années) → offre Gold → réponse aux objections → paiement + reçu → Google Form → livraison < 24 h → message J+1 + demande de vidéo ou capture → offre VIP / parrainage.

## 7. Plan de lancement 30 jours (Facebook + WhatsApp)
| Période | Actions | Budget pubs | Objectif / KPI |
|---|---|---|---|
| J1–J3 | Page Facebook « {BRAND_NAME} » (gratuite), WhatsApp Business (catalogue + réponses rapides), 3 exemples de CV, Google Form, 5 créatives (1 par métier) | 0 DH | Tout est prêt |
| J4–J8 | Test : 2 pubs × 10 DH/jour × 5 jours. 18–35 ans, tout le Maroc, fil Facebook uniquement. + 1 publication gratuite par jour | 100 DH au total | CTR > 1,5 % ; coût par conversation WhatsApp < 5 DH |
| J9–J14 | Couper la pub faible, mettre 10 DH/jour sur la gagnante, payés avec les premières ventes. 1 vidéo gratuite par jour + répondre à tous les commentaires | 10 DH/jour (sur le chiffre d'affaires) | 3 à 6 ventes ; 2 captures d'écran |
| J15–J21 | Pousser Gold, relancer les « Je vais réfléchir », parrainage : 50 DH pour les deux après livraison | 15–20 DH/jour | 20–30 % des conversations → vente |
| J22–J30 | Scaler les 2 meilleures pubs, poster les captures et vidéos, offre VIP aux anciens clients | 20–30 DH/jour | 10 à 20 ventes Gold sur le mois |

## 8. Règles de conformité (à ne jamais casser)
- Jamais : « visa garanti », « contrat garanti », « emploi garanti ».
- Toujours : « Nous envoyons votre CV à 200 entreprises et augmentons vos chances. »
- CV : pas de photo, pas de date de naissance, pas de situation familiale, format simple ATS.
- Pas de promesse de résultat. Pas de fausse urgence. Prix clairs.
"""

# ---------------------------------------------------------------------------
# 2. CV TEMPLATE + EXAMPLE + COVER LETTER + RULES
# ---------------------------------------------------------------------------

CV_TEMPLATE = """[PRÉNOM NOM]
[Ville, Maroc] | [Téléphone WhatsApp] | [Adresse e-mail]

PROFIL PROFESSIONNEL
[Ligne 1 : métier + années d'expérience + secteur.]
[Ligne 2 : compétences techniques principales avec des chiffres.]
[Ligne 3 : objectif au Canada + disponibilité (permis, mobilité, langues).]

COMPÉTENCES CLÉS
• [Compétence technique 1]
• [Compétence technique 2]
• [Compétence technique 3]
• [Compétence technique 4]
• [Compétence technique 5]
• [Compétence technique 6]
• [Compétence technique 7]
• [Compétence technique 8]

EXPÉRIENCE PROFESSIONNELLE
[Intitulé du poste] — [Entreprise], [Ville, Maroc]
[MM/AAAA] – [MM/AAAA]
• [Action + chiffre + résultat, 1 à 2 lignes]
• [Action + chiffre + résultat, 1 à 2 lignes]
• [Action + chiffre + résultat, 1 à 2 lignes]

[Intitulé du poste] — [Entreprise], [Ville, Maroc]
[MM/AAAA] – [MM/AAAA]
• [Action + chiffre + résultat, 1 à 2 lignes]
• [Action + chiffre + résultat, 1 à 2 lignes]
• [Action + chiffre + résultat, 1 à 2 lignes]

FORMATION
[Diplôme] — [Établissement], [Ville]
[Année]
[Certification ou permis, si utile]

LANGUES
• Arabe : langue maternelle
• Français : [niveau]
• Anglais : [niveau]
"""

CV_EXAMPLE = """YOUSSEF EL AMRANI
Agadir, Maroc | +212 6 12 34 56 78 (WhatsApp) | youssef.elamrani@email.com

PROFIL PROFESSIONNEL
Électricien de construction avec 3 ans d'expérience sur des chantiers résidentiels et commerciaux à Agadir.
Installé plus de 400 points électriques, 50 panneaux et 30 tableaux de distribution conformes aux normes de sécurité.
Disponible pour le Canada, mobile, permis de conduire B, prêt à passer les certifications canadiennes.

COMPÉTENCES CLÉS
• Installation de câblage électrique (résidentiel et commercial)
• Pose et raccordement de panneaux électriques et tableaux de distribution
• Lecture de plans et de schémas électriques
• Tests de continuité, de tension et de mise à la terre
• Respect des normes de sécurité sur chantier et port des EPI
• Travail en hauteur et utilisation sécurisée des échelles
• Utilisation d'outils : multimètre, pince ampèremétrique, perceuse, filerie
• Travail en équipe et coordination avec plombiers et menuisiers

EXPÉRIENCE PROFESSIONNELLE
Électricien de chantier — Bâtiment Atlas, Agadir
2023 – 2025
• Installé plus de 400 points électriques (prises, interrupteurs, éclairage) sur 12 chantiers résidentiels.
• Posé et raccordé 50 panneaux électriques et 30 tableaux de distribution, avec tests de sécurité à 100 % avant livraison.
• Réduit les retouches de fin de chantier de 20 % en préparant les listes de matériel et en vérifiant les plans avant chaque intervention.

Électricien — Construction Souss, Agadir
2021 – 2023
• Réalisé le câblage complet de 8 immeubles (120 appartements) en équipe de 5.
• Diagnostiqué et réparé une moyenne de 15 pannes électriques par semaine, avec un délai moyen de 2 heures.
• Formé 4 apprentis au respect des EPI et aux procédures de sécurité sur chantier.

FORMATION
Diplôme de Technicien Spécialisé en Électricité de Bâtiment — OFPPT, Agadir
2021
Certificat de sécurité sur chantier (EPI) — 2022

LANGUES
• Arabe : langue maternelle
• Français : courant (lecture de plans, rapports)
• Anglais : intermédiaire (vocabulaire technique)
"""

COVER_LETTER = """Youssef El Amrani
Agadir, Maroc | +212 6 12 34 56 78 | youssef.elamrani@email.com

À l'attention de [Nom du recruteur / Équipe RH]
[Entreprise], [Ville, Province canadienne]

Objet : Candidature au poste d'électricien de construction

Madame, Monsieur,
Je vous écris pour le poste d'électricien de construction que vous avez publié.
Diplômé de l'OFPPT en 2021, je travaille comme électricien depuis 3 ans.
À ce jour, j'ai installé plus de 400 points électriques et raccordé 50 panneaux.
J'ai aussi posé 30 tableaux de distribution, tous testés avant livraison.
Je lis les plans électriques et je respecte les règles de sécurité sur chantier.
Je travaille en équipe de 5 électriciens et je forme les apprentis.
Je suis disponible pour le Canada, mobile et titulaire d'un permis B.
Je parle arabe, français et anglais technique.
Je suis prêt à passer les certifications canadiennes et à apprendre le Code canadien de l'électricité.
Je cherche un emploi stable et je veux m'installer à long terme au Canada.
Je peux commencer dans un délai de [nombre] semaines après l'accord.
Mon CV ci-joint détaille mes réalisations avec des chiffres.
Je suis joignable sur WhatsApp au +212 6 12 34 56 78 pour un entretien vidéo.
Merci pour votre temps, et cordialement, Youssef El Amrani.

(Corps de la lettre : 15 lignes, hors en-tête.)
"""

CV_RULES = """### Les 5 règles ATS (à ne jamais casser)

- **Pas de photo, pas de date de naissance, pas de situation familiale, pas de nationalité.** Un CV canadien ne les contient pas.
- **1 page, mise en page simple.** Pas de colonnes, pas de tableaux, pas de zones de texte, pas d'icônes. Une seule police (Calibri ou Arial, 10–11 pt).
- **Fichier :** `.docx` ou PDF texte. Jamais une image scannée ou une photo de papier.
- **Mots-clés de l'offre.** Reprendre le titre exact du poste et les mots de l'employeur (ex. « électricien de construction », « lecture de plans », « sécurité sur chantier »).
- **Des chiffres dans chaque poste.** Exemple : « Installé 50 panneaux électriques », « réduit les retards de 20 % ». Pas de mots génériques comme « travailleur acharné ».

### Structure (dans cet ordre)

1. Nom complet + ville, Maroc + téléphone WhatsApp + e-mail (une seule ligne)
2. Profil professionnel — 3 lignes
3. Compétences clés — 8 puces
4. Expérience professionnelle — la plus récente d'abord, 3 puces par poste
5. Formation
6. Langues

### Mots-clés canadiens par métier

| Métier | Mots à utiliser |
|---|---|
| Construction | installation électrique, câblage, lecture de plans, EPI, sécurité sur chantier, travail en hauteur |
| Hôtellerie-restauration | service à la clientèle, hygiène alimentaire, préparation des commandes, travail en équipe, gestion des stocks |
| Conduite | permis de conduire B, livraison, transport de marchandises, ponctualité, inspection du véhicule |
| Santé (soins infirmiers) | soins aux patients, prévention des infections, dossiers médicaux, collaboration avec l'équipe soignante |
| Métiers généraux | maintenance, entretien, manutention, contrôle qualité, respect des délais |
"""

# ---------------------------------------------------------------------------
# 3. FACEBOOK ADS (Darija)
# ---------------------------------------------------------------------------

ADS = [
    {
        "vertical": "Construction",
        "hook": "خدام فالبني؟ الـ CV ديالك كايخسرك فرص فكندا!",
        "text": """خدام فالبني ولا الصناعة؟ كندا كتقلب على ناس بحالك، ولكن الشركات كتفرزو الـ CV الصحيح.
المشكل: الـ CV ديالك مكتوب للمغرب، ماشي لكندا.
الحل: كنكتبو ليك CV كندي احترافي بالفرنسية (ATS) + Lettre de motivation، ونصيفطوه لأكثر من 200 شركة كندية. الخدمة فأقل من 24 ساعة.
ما كناوعدوكش بفيزا ولا بعقد — غير كنزيدو فرصك.
صيفط كلمة 'Canada' على واتساب دابا.""",
        "visual": "Video 10–15 s (9:16): close-up of a printed CV « Avant » crossed out, then « Après » in clean ATS layout with Canadian keywords. Background: construction site (Canva Free stock). On-screen text: « CV kandi ATS » + « 200 entreprises ».",
        "headline": "CV كندي احترافي فأقل من 24 ساعة",
    },
    {
        "vertical": "Hospitality",
        "hook": "خدام فالفندق ولا المطعم؟ شوف هادشي...",
        "text": """خدام فالفندق، كافيه ولا مطعم؟ عندك التجربة، ولكن الـ CV ديالك ما كايوصلش.
كندا محتاجة ناس فالفندقة والطبخ والخدمة.
حنا كنكتبو ليك CV كندي احترافي بالفرنسية (ATS) + Lettre de motivation، ونصيفطوه لأكثر من 200 شركة.
فأقل من 24 ساعة، بلا ما تضيع الوقت.
ما كناوعدوكش بفيزا ولا بعقد — غير كنزيدو فرصك.
صيفط كلمة 'Canada' على واتساب.""",
        "visual": "Video 10–15 s (9:16): hands of a waiter/chef at work (Canva Free stock), then screen capture of the CV with a green check « ATS OK ». On-screen text: « 24h ».",
        "headline": "من المغرب لكندا: CV + 200 شركة",
    },
    {
        "vertical": "Driving",
        "hook": "عندك رخصة سياقة؟ الخدمة كتسنّاك فكندا.",
        "text": """سواق؟ كندا محتاجة سائقين فالنقل والليفريزون.
الشركات كتقلب على CV واضح ومنظم، بالفرنسية ولا بالإنجليزية.
حنا كنكتبو ليك CV كندي احترافي (ATS) + Lettre de motivation، ونصيفطوه لأكثر من 200 شركة.
فأقل من 24 ساعة.
ما كناوعدوكش بفيزا ولا بعقد — غير كنزيدو فرصك.
صيفط كلمة 'Canada' على واتساب.""",
        "visual": "Video 10–15 s (9:16): road/highway or truck shot (Canva Free stock), then the CV with « Permis B » highlighted. On-screen text: « Canada ».",
        "headline": "Gold: CV + Lettre + إرسال لـ 200 شركة",
    },
    {
        "vertical": "Nursing",
        "hook": "ممرض(ة)؟ التجربة ديالك تستاهل CV كندي صحيح.",
        "text": """ممرض(ة) ولا مساعد صحي؟ التجربة ديالك غالية، ولكن الـ CV كايخليها تضيع.
كنكتبو ليك CV كندي احترافي بالفرنسية (ATS) + Lettre de motivation، ونصيفطوه لأكثر من 200 شركة ومؤسسة صحية.
الخدمة فأقل من 24 ساعة.
ما كناوعدوكش بفيزا ولا بعقد — غير كنزيدو فرصك.
صيفط كلمة 'Canada' على واتساب.""",
        "visual": "Video 10–15 s (9:16): hospital corridor/care hands (Canva Free stock), then the CV + « Lettre de motivation » page. On-screen text: « 24h ».",
        "headline": "الخدمة فكندا كتبدا بـ CV صحيح",
    },
    {
        "vertical": "General trades",
        "hook": "عندك صنعة وما عارفتش منين تبدا مع كندا؟",
        "text": """عندك صنعة ولا ديبلوم وما عارفتش منين تبدا؟ سواء كنت فالصناعة، الفلاحة، الصيانة ولا أي مهنة يدوية: عندك فرص فكندا.
المشكل ماشي فالتجربة ديالك، المشكل فالـ CV لي ما كايتفهمش عند الشركات الكندية.
حنا كنكتبو ليك CV كندي احترافي (ATS) + Lettre de motivation، ونصيفطوه لأكثر من 200 شركة.
فأقل من 24 ساعة.
ما كناوعدوكش بفيزا ولا بعقد — غير كنزيدو فرصك.
صيفط كلمة 'Canada' على واتساب.""",
        "visual": "Video 10–15 s (9:16): fast montage of trades (site, kitchen, truck, warehouse — Canva Free stock), then the ATS CV. On-screen text: « CV + 200 entreprises ».",
        "headline": "صيفط 'Canada' على واتساب دابا",
    },
]

HEADLINES = [
    "CV كندي احترافي فأقل من 24 ساعة",
    "من المغرب لكندا: CV + 200 شركة",
    "Gold: CV + Lettre + إرسال لـ 200 شركة",
    "الخدمة فكندا كتبدا بـ CV صحيح",
    "صيفط 'Canada' على واتساب دابا",
]

# ---------------------------------------------------------------------------
# 4. WHATSAPP BUSINESS AUTOMATION (Darija)
# ---------------------------------------------------------------------------

WHATSAPP = [
    {
        "title": "1 · Welcome message",
        "when": "When the client sends: « Canada », « Salam », or « CV »",
        "text": f"""سلام [الاسم]! مرحبا بيك فـ {BRAND_NAME} 👋
باش نوجهك للعرض المناسب، جاوبني على 3 أسئلة:
1) شنو هي الصنعة أو الوظيفة لي باغي؟
2) واش عندك ديبلوم؟ (شنو هو؟)
3) شحال عندك من سنة تجربة فهاد المجال؟""",
    },
    {
        "title": "2 · Offer message (push Gold)",
        "when": "After the client answers the 3 questions",
        "text": """شكراً على الأجوبة! هادو 3 عروض:
1) Basic — 149 درهم: CV كندي احترافي بالفرنسية (ATS).
2) Gold ⭐ الأكثر طلباً — 349 درهم: CV + Lettre de motivation + إرسال الـ CV لأكثر من 200 شركة كندية.
3) VIP — 599 درهم: Gold + متابعة شخصية + تعديلات 30 يوم + نصائح للمقابلة.
Gold هو الأنسب للأغلبية: CV كامل + 200 شركة. ما كناوعدوكش بفيزا ولا بعقد — كنزيدو فرصك. واش نمشيو بـ Gold؟""",
    },
    {
        "title": "3a · Objection — « Too expensive » (غالي)",
        "when": "Client says: « غالي » / « الثمن بزاف »",
        "text": """نفهمك. خلينا نحسبوها: 349 درهم = CV + Lettre + 200 شركة. يعني تقريباً 1.7 درهم للشركة.
وإلا بغيتي تبدا خفيف، كاين Basic بـ 149 درهم.
المهم هو الـ CV يكون صحيح. شنو كاين فميزانيتك دابا؟""",
    },
    {
        "title": "3b · Objection — « Is it guaranteed? » (مضمون؟)",
        "when": "Client says: « واش مضمون؟ » / « واش غادي نلقى خدمة؟ »",
        "text": """سؤال مهم: لا، ما كنضمنوش لا الفيزا ولا العقد.
لي كنضمنو: CV كندي احترافي (ATS) + Lettre de motivation + إرسالو لأكثر من 200 شركة.
هادشي كيزيد من فرصك، والقرار الأخير عند الشركة والهجرة.""",
    },
    {
        "title": "3c · Objection — « Is this a scam? » (نصب/سكام؟)",
        "when": "Client says: « واش هادشي نصب؟ » / « كيفاش نثق فيك؟ »",
        "text": """نفهمك، الاحتياط واجب.
حنا {BRAND_NAME}، الصفحة جديدة، ولهذا ما كنعطيوكش أرقام مزيفة.
1) كنصيفط ليك مثال CV كندي حقيقي مجاناً قبل ما تخلص.
2) الخلاص عبر CIH / Attijari / Cash Plus / WafaCash / Orange Money، وكل عملية عندها ريسيت.
3) من بعد الخلاص كنصيفط ليك تصويرة من الخدمة، والتوصيل فأقل من 24 ساعة.
وإلا بغيتي، تواصل معايا فواتساب فيديو دقيقة باش تشوف الشغل بعينيك.""",
    },
    {
        "title": "3d · Objection — « I'll think about it » (غادي نفكر)",
        "when": "Client says: « غادي نفكر » / « نخليها بعد »",
        "text": """ماشي مشكل، خد وقتك.
غير باش نعاونك: المشكل فالثمن ولا فالثقة؟
إلا كان فالثمن، نقدر نقسمها على جوج دفعات.
وإلا كان فالثقة، نصيفط ليك مثال CV كامل.
نعيط ليك غدا؟""",
    },
    {
        "title": "4 · Payment message",
        "when": "Client agrees to buy (Gold or VIP)",
        "text": f"""مزيان! باش نبداو، اختار طريقة الخلاص:
{PAYMENT_LINES}
من بعد الخلاص، صيفط تصويرة الريسيت هنا.
وعمر هاد الفورم: [LINK HERE]
الخدمة كتوصلك فأقل من 24 ساعة بعد ما نوصلنا الخلاص + الفورم.""",
    },
    {
        "title": "5 · After payment",
        "when": "Right after the client sends the receipt photo",
        "text": """توصلنا الخلاص، شكراً [الاسم]!
دابا عمر هاد الفورم باش نعرفو معلوماتك بالضبط: [LINK HERE]
من بعد الفورم كنبداو الخدمة، وكتوصلك فأقل من 24 ساعة.
إلا كان عندك سؤال، صيفط هنا.""",
    },
    {
        "title": "6 · After delivery (24 h)",
        "when": "When you send the CV + Lettre, about 24 h later",
        "text": """سلام [الاسم]! هاك CV الكندي + Lettre de motivation، تأكد من المعلومات.
الـ CV ديالك تصيفط لأكثر من 200 شركة، إن شاء الله تسمع خبار مزيانة.
باش تعاون ناس آخرين: واش تقدر تصيفط فيديو قصير (10-15 ثانية) ولا تصويرة من الرسالة كتشكر فينا؟ (نخبيو رقمك)
وكتاخد هدية مجانية: تعديل إضافي للـ CV أو Lettre جديدة.
صيفط الفيديو ولا التصويرة هنا 🙏""",
    },
]

# ---------------------------------------------------------------------------
# 5. ANSWERS + WHAT IS STILL NEEDED
# ---------------------------------------------------------------------------

ANSWERS = [
    {
        "q": "Page/shop name, WhatsApp number, target area",
        "a": f"No page yet → free working page name « {BRAND_NAME} ». Target: {TARGET_AREA}. WhatsApp: {WHATSAPP_NUMBER}.",
    },
    {
        "q": "Real proof",
        "a": "Screenshots. Show real captures: delivered CV (name hidden), WhatsApp thank-you messages (number hidden, with client agreement), payment receipts (data hidden), before/after CV. No fake numbers, no fake testimonials. Until the first client: show the Youssef CV example + the cover letter.",
    },
    {
        "q": "Facebook Ads budget + payment methods",
        "a": f"{ADS_BUDGET}. Payment: {PAYMENT_METHODS_SHORT}. Bank RIB, Cash Plus and WafaCash phone details and the Orange Money number stay as visible placeholders.",
    },
]

REMAINING = [
    f"WhatsApp number: « {WHATSAPP_NUMBER} » has 7 digits after +212. A Moroccan mobile number has 9 digits (for example +212 7 12 34 56 78). Send the 2 missing digits.",
    "Real payment details, to replace in content.py → PAYMENT_METHODS: CIH RIB, Attijari RIB, Cash Plus (name + phone), WafaCash (name + phone), Orange Money number.",
    "Google Form link, to replace [LINK HERE] in the WhatsApp scripts.",
    "Screenshots of your first deliveries, to post on the Facebook page as proof.",
]
