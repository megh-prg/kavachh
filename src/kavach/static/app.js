"use strict";

const T = {
  en: {
    countryLabel: "Country",
    langLabel: "Language",
    heroTitle: "Got a suspicious message?",
    heroSub: "Paste it, say it or share a screenshot. Kavach tells you in seconds if it's a scam, why, and what to do.",
    chipFree: "Free, no sign-up",
    chipPrivate: "Messages not stored",
    chipVoice: "Answers out loud",
    pasteLabel: "Paste or type the message",
    placeholder: "e.g. Your package could not be delivered. Pay the small redelivery fee here…",
    checkBtn: "Check message",
    checking: "Checking…",
    or: "or",
    micIdle: "Speak it",
    micRecording: "Listening… tap to stop",
    micWorking: "Understanding…",
    micHint: "Read it out or describe it",
    shotBtn: "Screenshot",
    shotHint: "Pick a picture of the message",
    reading: "Reading…",
    readFromImage: "Text read from the screenshot",
    errImage: "Couldn't read a message in that screenshot. Try a clearer one, or type the message.",
    errImageOff: "Screenshot checking isn't available right now. Please type the message.",
    feedbackQ: "Was this right?",
    feedbackThanks: "Thanks! This helps Kavach get better.",
    statsLink: "Stats",
    guideLink: "Scam guide",
    why: "Why",
    whatToDo: "What to do",
    listen: "Listen",
    responded: "If you already responded",
    getHelp: "Get help",
    copyComplaint: "Copy complaint text",
    copied: "Copied",
    installText: "Add Kavach to your phone. Then long-press any message or photo → Share → Kavach to check it.",
    installBtn: "Add to home screen",
    howTitle: "How it works",
    how1: "Paste the message, tap 🎤 and read it out, or pick a 📷 screenshot.",
    how2: "Kavach checks it against known scam tricks and suspicious links, and explains in plain words.",
    how3: "Install it, then share messages to Kavach straight from WhatsApp or SMS.",
    howItWorks: "How this scam works",
    rulesTitle: "Golden rules",
    commonTitle: "Common scams right now",
    allScams: "See all scam types →",
    faqTitle: "Questions",
    faq1q: "Is Kavach free?",
    faq1a: "Yes, completely free. No sign-up, no ads.",
    faq2q: "Are my messages stored?",
    faq2a: "No. The message is only used for the check. Phone, ID and card numbers are hidden before anything is sent to the AI. Screenshots are sent to the AI to be read and aren't saved. We only keep counts (how many checks, which scam types), never the message.",
    faq3q: "How accurate is it?",
    faq3a: "Kavach recognises common scam patterns, but no tool catches every new trick. That's why it never says 'safe'. If in doubt, don't pay and ask someone you trust.",
    faq4q: "Is this an official government app?",
    faq4a: "No. Kavach is an independent, free tool. For reporting, it points you to the official helplines and websites for your country.",
    faq5q: "How do I check straight from WhatsApp?",
    faq5a: "On Android, open Kavach in Chrome → ⋮ → 'Add to home screen'. Then in WhatsApp, long-press a message or photo → Share → Kavach.",
    disclaimer: "Kavach gives guidance, not a guarantee. If in doubt, don't pay and never share a code or PIN.",
    verdict: { SCAM: "🔴 This is a scam", SUSPICIOUS: "🟠 This looks suspicious", NO_RED_FLAGS: "🟢 No common scam signs found" },
    speakVerdict: { SCAM: "This is a scam.", SUSPICIOUS: "This message looks suspicious.", NO_RED_FLAGS: "No common scam signs found, but stay careful." },
    speakWhy: "Because",
    speakDo: "What you should do:",
    errEmpty: "Type or speak the message first.",
    errNetwork: "Couldn't reach the server. Please try again shortly.",
    errBusy: "Too many checks right now. Wait a minute and try again.",
    errMic: "Microphone isn't working. Allow microphone access, or type the message.",
    errVoice: "Couldn't understand the audio. Try again or type the message.",
    slow: "The server is waking up, the first check can take up to a minute…",
    complaint: (msg, verdict, date) => `On ${date} I received this suspicious message:\n\n"${msg}"\n\nKavach result: ${verdict}`,
  },
  hi: {
    countryLabel: "देश",
    langLabel: "भाषा",
    heroTitle: "कोई शक वाला मैसेज आया है?",
    heroSub: "मैसेज चिपकाएँ, बोलें या स्क्रीनशॉट दें। Kavach कुछ सेकंड में बताएगा कि यह ठगी है या नहीं, क्यों, और अब क्या करें।",
    chipFree: "मुफ़्त, कोई साइन-अप नहीं",
    chipPrivate: "मैसेज सेव नहीं होते",
    chipVoice: "जवाब बोलकर सुनाता है",
    pasteLabel: "मैसेज यहाँ चिपकाएँ या लिखें",
    placeholder: "जैसे: आपका बिजली कनेक्शन आज रात कट जाएगा…",
    checkBtn: "जाँच करें",
    checking: "जाँच हो रही है…",
    or: "या",
    micIdle: "बोलकर पूछें",
    micRecording: "सुन रहे हैं… रोकने के लिए दबाएँ",
    micWorking: "समझ रहे हैं…",
    micHint: "मैसेज पढ़कर सुनाइए",
    shotBtn: "स्क्रीनशॉट",
    shotHint: "मैसेज की फ़ोटो चुनें",
    reading: "पढ़ रहे हैं…",
    readFromImage: "स्क्रीनशॉट में यह पढ़ा गया",
    errImage: "स्क्रीनशॉट में मैसेज पढ़ नहीं पाए। साफ़ स्क्रीनशॉट चुनें या मैसेज लिखें।",
    errImageOff: "अभी स्क्रीनशॉट जाँच उपलब्ध नहीं है। मैसेज लिखकर भेजें।",
    feedbackQ: "क्या यह सही लगा?",
    feedbackThanks: "धन्यवाद! इससे Kavach बेहतर होता है।",
    statsLink: "आँकड़े",
    guideLink: "ठगी गाइड",
    why: "क्यों",
    whatToDo: "क्या करें",
    listen: "सुनें",
    responded: "अगर आप जवाब दे चुके हैं",
    getHelp: "मदद लें",
    copyComplaint: "शिकायत का टेक्स्ट कॉपी करें",
    copied: "कॉपी हो गया",
    installText: "Kavach को फ़ोन में जोड़ें, फिर किसी भी मैसेज या फ़ोटो पर लंबा दबाएँ → Share → Kavach।",
    installBtn: "होम स्क्रीन पर जोड़ें",
    howTitle: "कैसे काम करता है",
    how1: "मैसेज चिपकाएँ, 🎤 दबाकर पढ़कर सुनाएँ, या 📷 स्क्रीनशॉट चुनें।",
    how2: "Kavach ठगी के जाने-पहचाने तरीकों और नकली लिंक से जाँचता है और आसान भाषा में बताता है।",
    how3: "ऐप जोड़ें, फिर WhatsApp या SMS से सीधे Kavach पर शेयर करें।",
    howItWorks: "यह ठगी कैसे होती है",
    rulesTitle: "सुनहरे नियम",
    commonTitle: "अभी चल रही आम ठगी",
    allScams: "सभी तरह की ठगी देखें →",
    faqTitle: "अक्सर पूछे जाने वाले सवाल",
    faq1q: "क्या Kavach मुफ़्त है?",
    faq1a: "हाँ, पूरी तरह मुफ़्त। कोई साइन-अप नहीं, कोई विज्ञापन नहीं।",
    faq2q: "क्या मेरे मैसेज सेव होते हैं?",
    faq2a: "नहीं। मैसेज सिर्फ़ जाँच के लिए इस्तेमाल होता है। AI को भेजने से पहले फ़ोन नंबर, आधार और कार्ड नंबर छुपा दिए जाते हैं। स्क्रीनशॉट पढ़ने के लिए AI को भेजा जाता है, सेव नहीं होता। हम सिर्फ़ गिनती रखते हैं (कितनी जाँच, कौन-सी ठगी), मैसेज नहीं।",
    faq3q: "Kavach कितना सही है?",
    faq3a: "Kavach आम ठगी के तरीके पहचानता है, लेकिन हर नई ठगी पकड़ना मुमकिन नहीं। इसलिए हम कभी 'सुरक्षित' नहीं कहते। शक हो तो पैसे न भेजें और किसी भरोसेमंद से पूछें।",
    faq4q: "क्या यह सरकारी ऐप है?",
    faq4a: "नहीं। Kavach एक स्वतंत्र, मुफ़्त टूल है। शिकायत के लिए यह आपके देश की सरकारी हेल्पलाइन और वेबसाइट तक पहुँचाता है (भारत में 1930, cybercrime.gov.in और Chakshu)।",
    faq5q: "WhatsApp से सीधे कैसे जाँचें?",
    faq5a: "Android पर Chrome में Kavach खोलें → ⋮ → 'होम स्क्रीन पर जोड़ें'। फिर WhatsApp में मैसेज या फ़ोटो पर लंबा दबाएँ → Share → Kavach।",
    disclaimer: "Kavach सलाह देता है, गारंटी नहीं। शक हो तो पैसे न भेजें और OTP या PIN किसी को न बताएं।",
    verdict: { SCAM: "🔴 यह ठगी (स्कैम) है", SUSPICIOUS: "🟠 यह संदिग्ध है", NO_RED_FLAGS: "🟢 ठगी के आम संकेत नहीं मिले" },
    speakVerdict: { SCAM: "यह ठगी है।", SUSPICIOUS: "यह मैसेज संदिग्ध है।", NO_RED_FLAGS: "ठगी के आम संकेत नहीं मिले, फिर भी सावधान रहें।" },
    speakWhy: "क्योंकि",
    speakDo: "आप क्या करें:",
    errEmpty: "पहले मैसेज लिखें या बोलें।",
    errNetwork: "सर्वर से जुड़ नहीं पाए। थोड़ी देर बाद फिर कोशिश करें।",
    errBusy: "बहुत ज़्यादा जाँचें हो गईं, एक मिनट रुककर फिर कोशिश करें।",
    errMic: "माइक नहीं चल रहा। ब्राउज़र में माइक की अनुमति दें, या मैसेज लिखकर भेजें।",
    errVoice: "आवाज़ समझ नहीं आई। फिर से बोलें या मैसेज लिखें।",
    slow: "सर्वर जाग रहा है, पहली बार में एक मिनट तक लग सकता है…",
    complaint: (msg, verdict, date) => `मुझे ${date} को यह संदिग्ध मैसेज मिला:\n\n"${msg}"\n\nKavach के अनुसार: ${verdict}`,
  },
  es: {
    countryLabel: "País",
    langLabel: "Idioma",
    heroTitle: "¿Recibiste un mensaje sospechoso?",
    heroSub: "Pégalo, dilo en voz alta o comparte una captura. Kavach te dice en segundos si es una estafa, por qué y qué hacer.",
    chipFree: "Gratis, sin registro",
    chipPrivate: "No guardamos mensajes",
    chipVoice: "Respuestas en voz alta",
    pasteLabel: "Pega o escribe el mensaje",
    placeholder: "p. ej.: Tu paquete no pudo ser entregado. Paga la tarifa aquí…",
    checkBtn: "Revisar mensaje",
    checking: "Revisando…",
    or: "o",
    micIdle: "Dilo en voz alta",
    micRecording: "Escuchando… toca para parar",
    micWorking: "Entendiendo…",
    micHint: "Léelo o descríbelo",
    shotBtn: "Captura",
    shotHint: "Elige una imagen del mensaje",
    reading: "Leyendo…",
    readFromImage: "Texto leído de la captura",
    errImage: "No pudimos leer un mensaje en esa captura. Prueba con una más clara o escribe el mensaje.",
    errImageOff: "La revisión de capturas no está disponible ahora. Escribe el mensaje.",
    feedbackQ: "¿Fue correcto?",
    feedbackThanks: "¡Gracias! Esto ayuda a mejorar Kavach.",
    statsLink: "Estadísticas",
    guideLink: "Guía de estafas",
    why: "Por qué",
    whatToDo: "Qué hacer",
    listen: "Escuchar",
    responded: "Si ya respondiste",
    getHelp: "Pide ayuda",
    copyComplaint: "Copiar texto de denuncia",
    copied: "Copiado",
    installText: "Añade Kavach a tu teléfono. Luego mantén pulsado un mensaje o foto → Compartir → Kavach.",
    installBtn: "Añadir a la pantalla de inicio",
    howTitle: "Cómo funciona",
    how1: "Pega el mensaje, toca 🎤 y léelo, o elige una 📷 captura.",
    how2: "Kavach lo compara con trucos de estafa conocidos y enlaces sospechosos, y te lo explica con palabras sencillas.",
    how3: "Instálalo y comparte mensajes con Kavach directamente desde WhatsApp o SMS.",
    howItWorks: "Cómo funciona esta estafa",
    rulesTitle: "Reglas de oro",
    commonTitle: "Estafas comunes ahora",
    allScams: "Ver todos los tipos →",
    faqTitle: "Preguntas",
    faq1q: "¿Kavach es gratis?",
    faq1a: "Sí, totalmente gratis. Sin registro ni anuncios.",
    faq2q: "¿Se guardan mis mensajes?",
    faq2a: "No. El mensaje solo se usa para la revisión. Los números de teléfono, documentos y tarjetas se ocultan antes de enviarse a la IA. Las capturas se envían a la IA para leerlas y no se guardan. Solo guardamos recuentos, nunca el mensaje.",
    faq3q: "¿Qué tan preciso es?",
    faq3a: "Kavach reconoce patrones de estafa comunes, pero ninguna herramienta detecta todos los trucos nuevos. Por eso nunca dice 'seguro'. Si dudas, no pagues y pregunta a alguien de confianza.",
    faq4q: "¿Es una app oficial del gobierno?",
    faq4a: "No. Kavach es una herramienta independiente y gratuita. Para denunciar, te lleva a las líneas y webs oficiales de tu país.",
    faq5q: "¿Cómo reviso directamente desde WhatsApp?",
    faq5a: "En Android, abre Kavach en Chrome → ⋮ → 'Añadir a pantalla de inicio'. Luego, en WhatsApp, mantén pulsado un mensaje o foto → Compartir → Kavach.",
    disclaimer: "Kavach orienta, no garantiza. Si dudas, no pagues y nunca compartas un código o PIN.",
    verdict: { SCAM: "🔴 Esto es una estafa", SUSPICIOUS: "🟠 Esto parece sospechoso", NO_RED_FLAGS: "🟢 Sin señales comunes de estafa" },
    speakVerdict: { SCAM: "Esto es una estafa.", SUSPICIOUS: "Este mensaje parece sospechoso.", NO_RED_FLAGS: "No hay señales comunes de estafa, pero ten cuidado." },
    speakWhy: "Porque",
    speakDo: "Qué debes hacer:",
    errEmpty: "Primero escribe o di el mensaje.",
    errNetwork: "No se pudo conectar con el servidor. Inténtalo de nuevo en un momento.",
    errBusy: "Demasiadas revisiones ahora. Espera un minuto e inténtalo de nuevo.",
    errMic: "El micrófono no funciona. Permite el acceso al micrófono o escribe el mensaje.",
    errVoice: "No se entendió el audio. Inténtalo de nuevo o escribe el mensaje.",
    slow: "El servidor se está activando, la primera revisión puede tardar hasta un minuto…",
    complaint: (msg, verdict, date) => `El ${date} recibí este mensaje sospechoso:\n\n"${msg}"\n\nResultado de Kavach: ${verdict}`,
  },
  pt: {
    countryLabel: "País",
    langLabel: "Idioma",
    heroTitle: "Recebeu uma mensagem suspeita?",
    heroSub: "Cole, fale ou compartilhe um print. O Kavach diz em segundos se é golpe, por quê e o que fazer.",
    chipFree: "Grátis, sem cadastro",
    chipPrivate: "Mensagens não são salvas",
    chipVoice: "Respostas em voz alta",
    pasteLabel: "Cole ou digite a mensagem",
    placeholder: "ex.: Sua encomenda está retida. Pague a taxa aqui…",
    checkBtn: "Verificar mensagem",
    checking: "Verificando…",
    or: "ou",
    micIdle: "Fale a mensagem",
    micRecording: "Ouvindo… toque para parar",
    micWorking: "Entendendo…",
    micHint: "Leia ou descreva",
    shotBtn: "Print",
    shotHint: "Escolha uma imagem da mensagem",
    reading: "Lendo…",
    readFromImage: "Texto lido do print",
    errImage: "Não conseguimos ler uma mensagem nesse print. Tente um mais nítido ou digite a mensagem.",
    errImageOff: "A verificação de prints não está disponível agora. Digite a mensagem.",
    feedbackQ: "Acertamos?",
    feedbackThanks: "Obrigado! Isso ajuda o Kavach a melhorar.",
    statsLink: "Estatísticas",
    guideLink: "Guia de golpes",
    why: "Por quê",
    whatToDo: "O que fazer",
    listen: "Ouvir",
    responded: "Se você já respondeu",
    getHelp: "Peça ajuda",
    copyComplaint: "Copiar texto da denúncia",
    copied: "Copiado",
    installText: "Adicione o Kavach ao celular. Depois, segure uma mensagem ou foto → Compartilhar → Kavach.",
    installBtn: "Adicionar à tela inicial",
    howTitle: "Como funciona",
    how1: "Cole a mensagem, toque em 🎤 e leia, ou escolha um 📷 print.",
    how2: "O Kavach compara com golpes conhecidos e links suspeitos e explica em palavras simples.",
    how3: "Instale e compartilhe mensagens com o Kavach direto do WhatsApp ou SMS.",
    howItWorks: "Como esse golpe funciona",
    rulesTitle: "Regras de ouro",
    commonTitle: "Golpes comuns agora",
    allScams: "Ver todos os tipos →",
    faqTitle: "Perguntas",
    faq1q: "O Kavach é grátis?",
    faq1a: "Sim, totalmente grátis. Sem cadastro e sem anúncios.",
    faq2q: "Minhas mensagens são salvas?",
    faq2a: "Não. A mensagem só é usada para a verificação. Números de telefone, documentos e cartões são ocultados antes de ir para a IA. Prints são enviados à IA para leitura e não são salvos. Guardamos só contagens, nunca a mensagem.",
    faq3q: "Qual a precisão?",
    faq3a: "O Kavach reconhece padrões comuns de golpe, mas nenhuma ferramenta pega todo truque novo. Por isso nunca diz 'seguro'. Na dúvida, não pague e pergunte a alguém de confiança.",
    faq4q: "É um app oficial do governo?",
    faq4a: "Não. O Kavach é uma ferramenta independente e gratuita. Para denunciar, ele indica os canais oficiais do seu país.",
    faq5q: "Como verificar direto do WhatsApp?",
    faq5a: "No Android, abra o Kavach no Chrome → ⋮ → 'Adicionar à tela inicial'. Depois, no WhatsApp, segure uma mensagem ou foto → Compartilhar → Kavach.",
    disclaimer: "O Kavach orienta, não garante. Na dúvida, não pague e nunca passe códigos ou senhas.",
    verdict: { SCAM: "🔴 Isto é golpe", SUSPICIOUS: "🟠 Isto parece suspeito", NO_RED_FLAGS: "🟢 Nenhum sinal comum de golpe" },
    speakVerdict: { SCAM: "Isto é golpe.", SUSPICIOUS: "Esta mensagem parece suspeita.", NO_RED_FLAGS: "Nenhum sinal comum de golpe, mas tenha cuidado." },
    speakWhy: "Porque",
    speakDo: "O que fazer:",
    errEmpty: "Primeiro digite ou fale a mensagem.",
    errNetwork: "Não foi possível conectar ao servidor. Tente de novo em instantes.",
    errBusy: "Muitas verificações agora. Espere um minuto e tente de novo.",
    errMic: "O microfone não está funcionando. Permita o acesso ou digite a mensagem.",
    errVoice: "Não entendemos o áudio. Tente de novo ou digite a mensagem.",
    slow: "O servidor está acordando, a primeira verificação pode levar até um minuto…",
    complaint: (msg, verdict, date) => `Em ${date} recebi esta mensagem suspeita:\n\n"${msg}"\n\nResultado do Kavach: ${verdict}`,
  },
  fr: {
    countryLabel: "Pays",
    langLabel: "Langue",
    heroTitle: "Un message suspect ?",
    heroSub: "Collez-le, dites-le ou partagez une capture. Kavach vous dit en quelques secondes si c'est une arnaque, pourquoi et quoi faire.",
    chipFree: "Gratuit, sans inscription",
    chipPrivate: "Messages non conservés",
    chipVoice: "Réponses à voix haute",
    pasteLabel: "Collez ou tapez le message",
    placeholder: "ex. : Votre colis n'a pas pu être livré. Payez les frais ici…",
    checkBtn: "Vérifier le message",
    checking: "Vérification…",
    or: "ou",
    micIdle: "Dites-le",
    micRecording: "J'écoute… touchez pour arrêter",
    micWorking: "Analyse…",
    micHint: "Lisez-le ou décrivez-le",
    shotBtn: "Capture",
    shotHint: "Choisissez une image du message",
    reading: "Lecture…",
    readFromImage: "Texte lu sur la capture",
    errImage: "Impossible de lire un message sur cette capture. Essayez-en une plus nette ou tapez le message.",
    errImageOff: "La vérification de captures n'est pas disponible. Tapez le message.",
    feedbackQ: "Est-ce juste ?",
    feedbackThanks: "Merci ! Cela aide Kavach à s'améliorer.",
    statsLink: "Statistiques",
    guideLink: "Guide des arnaques",
    why: "Pourquoi",
    whatToDo: "Que faire",
    listen: "Écouter",
    responded: "Si vous avez déjà répondu",
    getHelp: "Obtenir de l'aide",
    copyComplaint: "Copier le texte du signalement",
    copied: "Copié",
    installText: "Ajoutez Kavach à votre téléphone. Ensuite, appuyez longuement sur un message ou une photo → Partager → Kavach.",
    installBtn: "Ajouter à l'écran d'accueil",
    howTitle: "Comment ça marche",
    how1: "Collez le message, touchez 🎤 et lisez-le, ou choisissez une 📷 capture.",
    how2: "Kavach le compare aux arnaques connues et aux liens suspects, et explique simplement.",
    how3: "Installez-le, puis partagez vos messages vers Kavach depuis WhatsApp ou SMS.",
    howItWorks: "Comment fonctionne cette arnaque",
    rulesTitle: "Règles d'or",
    commonTitle: "Arnaques courantes",
    allScams: "Voir tous les types →",
    faqTitle: "Questions",
    faq1q: "Kavach est-il gratuit ?",
    faq1a: "Oui, entièrement. Sans inscription ni publicité.",
    faq2q: "Mes messages sont-ils conservés ?",
    faq2a: "Non. Le message ne sert qu'à la vérification. Les numéros de téléphone, de pièces d'identité et de cartes sont masqués avant l'envoi à l'IA. Les captures sont envoyées à l'IA pour être lues et ne sont pas conservées. Nous ne gardons que des totaux, jamais le message.",
    faq3q: "Est-ce fiable ?",
    faq3a: "Kavach reconnaît les arnaques courantes, mais aucun outil ne détecte toutes les nouvelles. C'est pourquoi il ne dit jamais « sûr ». En cas de doute, ne payez pas et demandez à une personne de confiance.",
    faq4q: "Est-ce une application officielle ?",
    faq4a: "Non. Kavach est un outil indépendant et gratuit. Pour signaler, il vous oriente vers les services officiels de votre pays.",
    faq5q: "Comment vérifier depuis WhatsApp ?",
    faq5a: "Sur Android, ouvrez Kavach dans Chrome → ⋮ → « Ajouter à l'écran d'accueil ». Puis dans WhatsApp, appuyez longuement sur un message ou une photo → Partager → Kavach.",
    disclaimer: "Kavach conseille, sans garantie. En cas de doute, ne payez pas et ne donnez jamais un code ou un PIN.",
    verdict: { SCAM: "🔴 C'est une arnaque", SUSPICIOUS: "🟠 Ceci semble suspect", NO_RED_FLAGS: "🟢 Aucun signe d'arnaque courant" },
    speakVerdict: { SCAM: "C'est une arnaque.", SUSPICIOUS: "Ce message semble suspect.", NO_RED_FLAGS: "Aucun signe d'arnaque courant, mais restez prudent." },
    speakWhy: "Parce que",
    speakDo: "Ce que vous devez faire :",
    errEmpty: "Tapez ou dites d'abord le message.",
    errNetwork: "Impossible de joindre le serveur. Réessayez dans un instant.",
    errBusy: "Trop de vérifications en ce moment. Attendez une minute et réessayez.",
    errMic: "Le micro ne fonctionne pas. Autorisez l'accès au micro ou tapez le message.",
    errVoice: "Audio incompris. Réessayez ou tapez le message.",
    slow: "Le serveur se réveille, la première vérification peut prendre jusqu'à une minute…",
    complaint: (msg, verdict, date) => `Le ${date}, j'ai reçu ce message suspect :\n\n"${msg}"\n\nRésultat Kavach : ${verdict}`,
  },
};

const $ = (id) => document.getElementById(id);
let lastResult = null;
let lastText = "";

const lang = () => KavachPrefs.lang;
const country = () => KavachPrefs.country;

function t(key) {
  return (T[lang()] || T.en)[key] ?? T.en[key];
}

// BCP 47 tag for dates and the spoken answer, e.g. hi-IN, en-GB, pt-BR.
function locale() {
  const c = country() === "OTHER" ? "" : country();
  const defaults = { hi: "hi-IN", en: c ? `en-${c}` : "en-US", es: c === "US" ? "es-US" : "es-ES", pt: "pt-BR", fr: c === "CA" ? "fr-CA" : "fr-FR" };
  return defaults[lang()] || "en-US";
}

function applyLanguage() {
  document.documentElement.lang = lang();
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  $("text").placeholder = t("placeholder");
  if (lastResult) render(lastResult);
  loadGuide();
}

async function loadGuide() {
  try {
    const data = await KavachGuide.load(lang(), country());
    KavachGuide.renderRules($("home-rules"), data.rules);
    const common = KavachGuide.forCountry(data.scams, country()).filter((s) => s.common || country() !== "IN");
    KavachGuide.renderScams($("home-scams"), common.slice(0, 6), lang());
  } catch {
    // The checker still works without the guide.
  }
}

function showError(message) {
  const el = $("error");
  el.textContent = message;
  el.hidden = !message;
}

// ---- checking ----

async function check(text, source = "web") {
  text = (text || "").trim();
  if (!text) return showError(t("errEmpty"));
  showError("");
  lastText = text;
  const btn = $("check");
  btn.disabled = true;
  btn.textContent = t("checking");
  const slowTimer = setTimeout(() => showError(t("slow")), 6000);
  try {
    const res = await fetch("/check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, lang: lang(), country: country(), source }),
    });
    if (res.status === 429) return showError(t("errBusy"));
    if (!res.ok) throw new Error(res.status);
    showResult(await res.json());
  } catch (e) {
    showError(t("errNetwork"));
  } finally {
    clearTimeout(slowTimer);
    btn.disabled = false;
    btn.textContent = t("checkBtn");
  }
}

function showResult(data) {
  showError("");
  lastResult = data;
  render(data);
  $("result").scrollIntoView({ behavior: "smooth", block: "start" });
  speak(data);
}

function render(data) {
  const box = $("result");
  const label = data.verdict_label;
  const cls = { SCAM: "scam", SUSPICIOUS: "suspicious", NO_RED_FLAGS: "clear" }[label];
  box.className = `panel result ${cls}`;
  $("verdict").textContent = t("verdict")[label];
  $("scam-type").textContent = data.scam_type && label !== "NO_RED_FLAGS" ? data.scam_type : "";
  // Risk meter: a scam fills it, otherwise it follows the score (6 points = scam).
  const pct = label === "SCAM" ? 100 : label === "SUSPICIOUS" ? Math.min(85, 35 + data.score * 8) : Math.min(25, 6 + data.score * 6);
  $("meter-fill").style.width = `${pct}%`;
  fillList($("reasons"), data.reasons);
  fillList($("advice"), data.advice);
  fillList($("responded"), data.if_responded);
  $("responded-box").hidden = !(data.if_responded || []).length;
  renderHelp(data.help || []);
  $("report").hidden = label === "NO_RED_FLAGS";
  const gid = (data.guide_ids || [])[0];
  $("guide-link").hidden = !gid;
  if (gid) $("guide-link").href = `/guide#scam-${gid}`;
  $("read-box").hidden = !data.extracted_text;
  $("read-text").textContent = data.extracted_text || "";
  if (data.check_id !== shownFeedbackFor) {
    shownFeedbackFor = data.check_id;
    $("feedback").querySelectorAll("button").forEach((b) => (b.disabled = false));
    $("feedback-thanks").hidden = true;
  }
  $("feedback").hidden = !data.check_id;
  box.hidden = false;
}

// Helplines and reporting sites for the user's country, chosen on the server.
function renderHelp(items) {
  const icons = { call: "📞", web: "🌐", tip: "💡" };
  $("help").replaceChildren(
    ...items.map((h) => {
      const node = document.createElement(h.href ? "a" : "p");
      node.textContent = `${icons[h.kind] || ""} ${h.label}`;
      if (h.href) {
        node.href = h.href;
        node.className = h.kind === "call" ? "action call" : "action";
        if (h.kind === "web") {
          node.target = "_blank";
          node.rel = "noopener";
        }
      } else {
        node.className = "tip";
      }
      return node;
    })
  );
}

function fillList(ul, items) {
  ul.replaceChildren(
    ...(items || []).map((text) => {
      const li = document.createElement("li");
      li.textContent = text;
      return li;
    })
  );
}

// ---- speaking the answer (browser text-to-speech) ----

function speechText(data) {
  const parts = [t("speakVerdict")[data.verdict_label]];
  if (data.reasons?.length) parts.push(t("speakWhy"), ...data.reasons);
  if (data.advice?.length) parts.push(t("speakDo"), ...data.advice);
  if (data.if_responded?.length) parts.push(t("responded"), ...data.if_responded);
  // Drop emojis and symbols so the voice doesn't read them out.
  return parts.join(". ").replace(/[\p{Extended_Pictographic}‍️]/gu, "").replace(/\.\s*\./g, ".").replace(/:\./g, ":");
}

function pickVoice(code) {
  const voices = speechSynthesis.getVoices();
  return voices.find((v) => v.lang === code) || voices.find((v) => v.lang.startsWith(code.slice(0, 2)));
}

function speak(data) {
  if (!("speechSynthesis" in window)) return;
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(speechText(data));
  const code = locale();
  u.lang = code;
  const voice = pickVoice(code);
  if (voice) u.voice = voice;
  u.rate = 0.9;
  speechSynthesis.speak(u);
}

// ---- voice input (recorded in the browser, transcribed on the server) ----

let recorder = null;
let chunks = [];

async function toggleRecording() {
  if (recorder && recorder.state === "recording") {
    recorder.stop();
    return;
  }
  if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) return showError(t("errMic"));
  let stream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  } catch {
    return showError(t("errMic"));
  }
  if ("speechSynthesis" in window) speechSynthesis.cancel();
  showError("");
  chunks = [];
  recorder = new MediaRecorder(stream);
  recorder.ondataavailable = (e) => e.data.size && chunks.push(e.data);
  recorder.onstop = async () => {
    stream.getTracks().forEach((tr) => tr.stop());
    setMic("working");
    await sendAudio(new Blob(chunks, { type: recorder.mimeType || "audio/webm" }));
    setMic("idle");
  };
  recorder.start();
  setMic("recording");
  // Stop automatically after 60 seconds.
  setTimeout(() => recorder && recorder.state === "recording" && recorder.stop(), 60000);
}

function setMic(state) {
  const mic = $("mic");
  mic.classList.toggle("recording", state === "recording");
  mic.disabled = state === "working";
  $("mic-label").textContent = t({ idle: "micIdle", recording: "micRecording", working: "micWorking" }[state]);
}

async function sendAudio(blob) {
  const ext = (blob.type.split("/")[1] || "webm").split(";")[0];
  const form = new FormData();
  form.append("audio", blob, `voice.${ext}`);
  form.append("lang", lang());
  try {
    const res = await fetch("/transcribe", { method: "POST", body: form });
    if (res.status === 429) return showError(t("errBusy"));
    if (!res.ok) return showError(t("errVoice"));
    const { text } = await res.json();
    if (!text) return showError(t("errVoice"));
    $("text").value = text;
    await check(text, "voice");
  } catch {
    showError(t("errNetwork"));
  }
}

// ---- screenshots ----

// Phone screenshots are large; shrink them in the browser so uploads are quick on slow networks.
async function shrink(file) {
  try {
    const img = await createImageBitmap(file);
    const scale = Math.min(1, 2000 / Math.max(img.width, img.height));
    if (scale === 1 && file.size < 1.5e6 && /jpe?g|png|webp/.test(file.type)) return file;
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(img.width * scale);
    canvas.height = Math.round(img.height * scale);
    canvas.getContext("2d").drawImage(img, 0, 0, canvas.width, canvas.height);
    return await new Promise((resolve) => canvas.toBlob((b) => resolve(b || file), "image/jpeg", 0.85));
  } catch {
    return file;
  }
}

async function checkImage(file) {
  if (!file) return;
  if ("speechSynthesis" in window) speechSynthesis.cancel();
  showError("");
  const btn = $("shot");
  btn.disabled = true;
  $("shot-label").textContent = t("reading");
  const slowTimer = setTimeout(() => showError(t("slow")), 8000);
  try {
    const form = new FormData();
    form.append("image", await shrink(file), "screenshot.jpg");
    form.append("lang", lang());
    form.append("country", country());
    const res = await fetch("/check-image", { method: "POST", body: form });
    if (res.status === 429) return showError(t("errBusy"));
    if (res.status === 503) return showError(t("errImageOff"));
    if (!res.ok) return showError(t("errImage"));
    const data = await res.json();
    lastText = data.extracted_text || "";
    showResult(data);
  } catch {
    showError(t("errNetwork"));
  } finally {
    clearTimeout(slowTimer);
    btn.disabled = false;
    $("shot-label").textContent = t("shotBtn");
  }
}

// ---- feedback ----

let shownFeedbackFor = null;

async function sendFeedback(helpful) {
  if (!lastResult?.check_id) return;
  $("feedback").querySelectorAll("button").forEach((b) => (b.disabled = true));
  $("feedback-thanks").hidden = false;
  try {
    await fetch("/feedback", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ check_id: lastResult.check_id, helpful }),
    });
  } catch {
    // Feedback is best-effort.
  }
}

// ---- report helpers ----

async function copyComplaint() {
  if (!lastResult) return;
  const date = new Date().toLocaleDateString(locale());
  const text = t("complaint")(lastText, t("verdict")[lastResult.verdict_label].replace(/^\S+\s/, ""), date);
  try {
    await navigator.clipboard.writeText(text);
    const label = $("copy").querySelector("span");
    label.textContent = t("copied");
    setTimeout(() => (label.textContent = t("copyComplaint")), 2000);
  } catch {
    showError(text);
  }
}

// ---- install (PWA) ----

let installEvent = null;
window.addEventListener("beforeinstallprompt", (e) => {
  e.preventDefault();
  installEvent = e;
  $("install").hidden = false;
});

// ---- startup ----

// Changing language or country re-renders; a shown result is re-checked so its help and
// wording match the new choice.
KavachPrefs.bind(() => {
  applyLanguage();
  if (lastResult && lastText && !lastResult.extracted_text) check(lastText);
});
$("check").addEventListener("click", () => check($("text").value));
$("text").addEventListener("keydown", (e) => {
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) check($("text").value);
});
$("mic").addEventListener("click", toggleRecording);
$("shot").addEventListener("click", () => $("shot-input").click());
$("shot-input").addEventListener("change", (e) => {
  checkImage(e.target.files[0]);
  e.target.value = "";
});
$("feedback").querySelectorAll("button").forEach((b) =>
  b.addEventListener("click", () => sendFeedback(b.dataset.vote === "1"))
);
$("listen").addEventListener("click", () => lastResult && speak(lastResult));
$("copy").addEventListener("click", copyComplaint);
$("install-btn").addEventListener("click", async () => {
  if (!installEvent) return;
  installEvent.prompt();
  await installEvent.userChoice;
  installEvent = null;
  $("install").hidden = true;
});
if ("speechSynthesis" in window) speechSynthesis.onvoiceschanged = () => {};

applyLanguage();

// Text shared from another app (e.g. WhatsApp → Share → Kavach) arrives as ?text=...
const params = new URLSearchParams(location.search);
const shared = [params.get("title"), params.get("text"), params.get("url")].filter(Boolean).join("\n");
if (params.get("image")) {
  // A shared screenshot: the service worker kept it in a cache for us.
  history.replaceState(null, "", "/");
  caches
    .open("kavach-share")
    .then(async (cache) => {
      const res = await cache.match("/shared-image");
      if (!res) return shared && check(shared);
      await cache.delete("/shared-image");
      await checkImage(await res.blob());
    })
    .catch(() => showError(t("errImage")));
} else if (shared) {
  $("text").value = shared;
  history.replaceState(null, "", "/");
  check(shared);
}

if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js");
