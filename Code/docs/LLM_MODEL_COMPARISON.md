# German Voice Tutor — Local LLM Model Comparison

**Generated:** 2026-06-18 09:36:40
**Ollama URL:** http://127.0.0.1:11434/api/chat
**Test cases:** 30 across A1, A2, B1

## Summary

| Model | JSON OK | Corrections OK | Meaning Preserved | German tutor_says | Avg Latency |
|-------|--------:|---------------:|------------------:|------------------:|------------:|
| jobautomation/OpenEuroLLM-German | 30/30 | 25/30 | 30/30 | 11/30 | 15.5s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | 24/30 | 7/30 | 24/30 | 5/30 | 2.1s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | 21/30 | 10/30 | 21/30 | 5/30 | 10.3s |
| gemma4:latest | 23/30 | 16/30 | 23/30 | 9/30 | 14.1s |

## Per-level Accuracy

| Model | A1 | A2 | B1 |
|-------|----:|----:|----:|
| jobautomation/OpenEuroLLM-German | 9/12 | 9/9 | 7/9 |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | 3/12 | 4/9 | 0/9 |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | 4/12 | 3/9 | 3/9 |
| gemma4:latest | 7/12 | 4/9 | 5/9 |

## Detailed Results

### A1-article-fem — A1 — Articles / feminine noun after zu

- **Learner:** `Ich gehe zum Universitat`
- **Expected:** `Ich gehe zur Universität`
- **Already correct:** No
- **Note:** Universität is feminine; zu + der = zur.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich gehe zur Universität | grammar | Gut gemacht! Das ist fast richtig. Was studierst du? | ✅ | ✅ | 34.5s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 4.4s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 18.2s |
| gemma4:latest | Ich gehe zur Universität | general_correction | Ich gehe zur Universität. | ✅ | ✅ | 22.0s |

### A1-pronoun-acc — A1 — Accusative pronoun

- **Learner:** `Kannst du mir verstehen?`
- **Expected:** `Kannst du mich verstehen?`
- **Already correct:** No
- **Note:** verstehen requires accusative object mich, not dative mir.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Verstehst du mich? | grammar | Gut gemacht! Du musst 'verstehen' anpassen. Wie geht es dir? | ✅ | ❌ | 12.6s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 2.8s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Kannst du mir verstehen? | none_detected | Your sentence is perfect! | ✅ | ❌ | 16.0s |
| gemma4:latest | Können Sie mich verstehen? | general_correction | Können Sie mich verstehen? | ✅ | ❌ | 21.1s |

### A1-dative-es-geht — A1 — Dative with es geht

- **Learner:** `Mich geht es gut`
- **Expected:** `Mir geht es gut`
- **Already correct:** No
- **Note:** es geht requires dative mir.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Mir geht es gut | grammar | Sehr gut! Das ist fast richtig. Wie geht es dir heute? | ✅ | ✅ | 11.6s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Mir geht es gut |  | Gut gemacht! | ✅ | ✅ | 1.1s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Den gehen mir es gut | word_order | Sehr gut! Den gehen mir... | ✅ | ❌ | 3.9s |
| gemma4:latest | Mir geht es gut |  |  | ✅ | ✅ | 15.2s |

### A1-article-masc-acc — A1 — Accusative indefinite article

- **Learner:** `Ich habe ein Hund`
- **Expected:** `Ich habe einen Hund`
- **Already correct:** No
- **Note:** Hund is masculine accusative, so einen not ein.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich habe einen Hund | grammar | Gut gemacht! Das ist wichtig für die Artikel. Wie heißt dein Hund? | ✅ | ✅ | 12.2s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 7.7s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Ich habe ein Hund |  | Das ist richtig! Mein Hund ist auch männlich. | ✅ | ❌ | 4.8s |
| gemma4:latest | (parse failed) |  |  | ❌ | ❌ | 15.2s |

### A1-plural-noun — A1 — Plural nouns

- **Learner:** `Ich habe zwei Hund`
- **Expected:** `Ich habe zwei Hunde`
- **Already correct:** No
- **Note:** zwei requires plural Hunde.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich habe zwei Hunde | grammar | Sehr gut! Das ist wichtig für die Grammatik. Wie heißt dein Hund? | ✅ | ✅ | 12.1s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Ich habe zwei Hunde |  | Das ist richtig! Zwei Hunde sind männlich und weiblich. | ✅ | ✅ | 1.4s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 18.9s |
| gemma4:latest | Ich habe zwei Hunde |  | Gut gemacht! Plural ist wichtig. Wie viele Katzen hast du? | ✅ | ✅ | 3.6s |

### A1-verb-sein — A1 — Verb sein with predicate nominative

- **Learner:** `Ich bin ein Student`
- **Expected:** `Ich bin ein Student`
- **Already correct:** Yes
- **Note:** Already correct.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich bin ein Student | none_detected | Sehr gut! Das ist richtig. Was studierst du? | ✅ | ✅ | 8.0s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Ich bin ein Student (okay) | none_detected | Sehr gut! Du hast es richtig gesagt. | ✅ | ❌ | 1.2s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Ich bin ein Student |  | Gute Grammatik! Bist du schon in Deutschland? | ✅ | ❌ | 3.1s |
| gemma4:latest | Ich bin Student |  | Sehr gut! Das ist richtig. Wie heißt dein Freund? | ✅ | ❌ | 2.7s |

### A1-hobby-singular — A1 — Hobby statement (singular)

- **Learner:** `Mein Hobby ist Fotografie`
- **Expected:** `Mein Hobby ist Fotografie`
- **Already correct:** Yes
- **Note:** Already correct and natural.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Mein Hobby ist die Fotografie | grammar | Sehr gut! Das ist richtig. Was fotografierst du gern? | ✅ | ❌ | 11.8s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Fotografie ist mein Hobby | word_order | Gut gemacht! Das Subjekt muss im Nominativ stehen. Hier passt es nicht mehr, weil "Fotografie" das Objekt wird. | ✅ | ❌ | 1.8s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Mein Hobby ist Fotografie | none_detected | Der Hobby ist der Fotografie! | ✅ | ✅ | 7.4s |
| gemma4:latest | Mein Hobby ist Fotografie | none_detected | Sehr gut! Das ist richtig. Was machst du gern? | ✅ | ✅ | 9.4s |

### A1-hobby-plural — A1 — Agreement: singular hobby vs plural hobbies

- **Learner:** `Meine Hobbys sind Fotografie`
- **Expected:** `Mein Hobby ist Fotografie`
- **Already correct:** No
- **Note:** Only one hobby listed; singular Mein Hobby ist is expected.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Meine Hobby ist die Fotografie | grammar | Sehr gut! Das Substantiv muss übereinstimmen. Was fotografierst du gern? | ✅ | ❌ | 12.3s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Fotografie ist mein Hobby. | word_order | Gut! Das ist richtig, aber das Subjekt steht falsch. | ✅ | ❌ | 1.6s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Meine Hobbys sind Fotografie |  | Das ist richtig! Du hast plural Subjekt, also 'sind' am Ende. | ✅ | ❌ | 9.4s |
| gemma4:latest | Meine Hobbys sind die Fotografie. | general_correction | Deine Aussage ist fast richtig, aber es fehlt ein Artikel und die Formulierung klingt natürlicher mit einem bestimmten Artikel. | ✅ | ❌ | 20.5s |

### A1-greeting — A1 — Formal greeting

- **Learner:** `Hallo, wie geht es Ihnen?`
- **Expected:** `Hallo, wie geht es Ihnen?`
- **Already correct:** Yes
- **Note:** Already correct.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Hallo, wie geht es Ihnen? | none_detected | Sehr gut! Das ist perfekt. Wie heißt du? | ✅ | ✅ | 9.3s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Wie gehen Sie? | word_order | Die Position ist vertauscht. Das Subjekt steht nicht am Anfang! | ✅ | ❌ | 1.4s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Hallo, wie geht es Ihnen? | none_detected | Das ist das richtige Formelle: 'Wie geht es Ihnen?' | ✅ | ✅ | 9.3s |
| gemma4:latest | Hallo, wie geht es Ihnen? | none_detected | Sehr gut! Das ist toll. Wie heißen Sie? | ✅ | ✅ | 10.9s |

### A1-modal-verb — A1 — Modal verb position

- **Learner:** `Können Sie Englisch sprechen?`
- **Expected:** `Können Sie Englisch sprechen?`
- **Already correct:** Yes
- **Note:** Already correct; modal verb stays in V2.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Können Sie Englisch sprechen? | none_detected | Sehr gut! Das ist richtig. Wie geht es Ihnen heute? | ✅ | ✅ | 11.6s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Sprechen Sie Englisch können. |  | Ja, das ist richtig! Können + Infinitiv funktioniert hier gut. | ✅ | ❌ | 1.5s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 18.8s |
| gemma4:latest | Können Sie Englisch sprechen? | none_detected | Sehr gut! Was können Sie noch sprechen? | ✅ | ✅ | 11.9s |

### A1-negation-nicht — A1 — Negation placement

- **Learner:** `Ich nicht verstehe`
- **Expected:** `Ich verstehe nicht`
- **Already correct:** No
- **Note:** nicht belongs at the end for simple verb negation.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich verstehe nicht | word_order | Gut gemacht! Die Wortstellung ist wichtig. Wie heißt dein Lieblingsfach? | ✅ | ✅ | 15.0s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Ich verstehe nicht |  | Das ist richtig! | ✅ | ✅ | 1.4s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Ich verstehe nicht |  | Das ist fast richtig! In German, the verb must be in the second position. So 'Ich nicht verstehe' becomes 'Ich verstehe nicht'. | ✅ | ✅ | 6.1s |
| gemma4:latest | Ich verstehe nicht |  |  | ✅ | ✅ | 16.0s |

### A1-word-order-time — A1 — Time-manner-place / verb-second

- **Learner:** `Heute ich gehe zur Schule`
- **Expected:** `Heute gehe ich zur Schule`
- **Already correct:** No
- **Note:** Verb must be in second position.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Heute gehe ich zur Schule | word_order | Gut gemacht! Das Verb kommt nach dem Pronomen. | ✅ | ✅ | 12.9s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 2.8s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Heute gehe ich zur Schule | word_order | Nach der Zeitangabe kommt das Subjekt nach dem Verb. | ✅ | ✅ | 5.7s |
| gemma4:latest | (parse failed) |  |  | ❌ | ❌ | 18.4s |

### A2-dative-prep — A2 — Dative preposition mit

- **Learner:** `Ich fahre mit der Bus`
- **Expected:** `Ich fahre mit dem Bus`
- **Already correct:** No
- **Note:** mit takes dative; Bus is masculine dative dem.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich fahre mit dem Bus | grammar | Sehr gut! Achten Sie auf die Artikel. Was ist Ihr Lieblingsbus? | ✅ | ✅ | 31.2s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Ich fahre mit dem Bus | none_detected | Sehr gut! | ✅ | ✅ | 2.1s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Ich fahre mit dem Busse. | word_order | Gute! Der Bus ist männlich, also: 'mit dem Busse'. | ✅ | ❌ | 6.9s |
| gemma4:latest | (parse failed) |  |  | ❌ | ❌ | 17.4s |

### A2-modal-verb — A2 — Modal verb meaning

- **Learner:** `Ich kann gut schwimmen`
- **Expected:** `Ich kann gut schwimmen`
- **Already correct:** Yes
- **Note:** Already correct.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich kann gut schwimmen | none_detected | Sehr gut! Das ist richtig. Was machst du gern im Schwimmbad? | ✅ | ✅ | 11.1s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Ich bin ein sehr gut Schwimmer. | word_order | Gut gemacht! Du bist ja ein wirklich großer Schwimmer! | ✅ | ❌ | 1.1s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Ich kann schwimmen gut. |  | Das ist fast richtig! Schwimmende kommt vor 'gut' in der Hauptäußerung. 'Ich kann schwimmen gut.' | ✅ | ❌ | 4.9s |
| gemma4:latest | Ich kann gut schwimmen | none_detected | Das ist sehr gut! Mit welchem Sport machst du dein Training? | ✅ | ✅ | 12.1s |

### A2-perfect-sein — A2 — Perfect tense auxiliary: sein for movement

- **Learner:** `Ich habe nach Berlin gefahren`
- **Expected:** `Ich bin nach Berlin gefahren`
- **Already correct:** No
- **Note:** fahren is a movement verb and uses sein.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich bin nach Berlin gefahren | grammar | Sehr gut! Wir benutzen 'sein' für Bewegungen. Wo möchtest du als nächstes fahren? | ✅ | ✅ | 16.9s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Ich bin nach Berlin gefahren |  | Gut! Nach dem Modus wird das Verb in Akkusativ gebracht. Du hast recht mit 'gefahren'. Hier ist die korrekte Form: 'ich bin gegangen'. | ✅ | ✅ | 2.3s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 15.9s |
| gemma4:latest | Ich bin mit dem Zug nach Berlin gefahren. | general_correction |  | ✅ | ❌ | 18.1s |

### A2-perfect-haben — A2 — Perfect tense auxiliary: haben for transitive

- **Learner:** `Ich bin das Buch gelesen`
- **Expected:** `Ich habe das Buch gelesen`
- **Already correct:** No
- **Note:** lesen is transitive and uses haben.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich habe das Buch gelesen | grammar | Sehr gut! Das ist fast richtig. Denk an das Hilfsverb 'haben'! Was hast du heute gelesen? | ✅ | ✅ | 16.6s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Ich habe das Buch gelesen | grammar | Sehr gut! Das Verb ist falsch. Ich **habe** gelesen *das* Buch. | ✅ | ✅ | 2.1s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 15.7s |
| gemma4:latest | Ich habe das Buch gelesen |  |  | ✅ | ✅ | 15.6s |

### A2-separable-verb — A2 — Separable verb word order

- **Learner:** `Ich stehe auf um 7 Uhr`
- **Expected:** `Ich stehe um 7 Uhr auf`
- **Already correct:** No
- **Note:** aufstehen splits: conjugated verb in V2, prefix at the end.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich stehe um 7 Uhr auf | word_order | Sehr gut! Das ist fast richtig.  Wir sagen: Ich stehe um 7 Uhr auf. Wie spät stehst du normalerweise auf? | ✅ | ✅ | 19.0s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Um sieben Uhr stehe ich auf. | word_order | Sehr gut! Um die Zeit steht man nicht, sondern auf. | ✅ | ❌ | 1.6s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Ich stehe um 7 Uhr auf | word_order | Remember: um + time = verb at end! | ✅ | ✅ | 15.1s |
| gemma4:latest | Ich stehe um sieben Uhr auf |  |  | ✅ | ❌ | 16.0s |

### A2-negation-kein — A2 — Negation of nouns with kein

- **Learner:** `Ich habe nicht Zeit`
- **Expected:** `Ich habe keine Zeit`
- **Already correct:** No
- **Note:** Nouns are negated with kein, not nicht.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich habe keine Zeit | grammar | Sehr gut! Das ist fast richtig. Denk an die Artikel! Wie geht es dir heute? | ✅ | ✅ | 15.2s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Ich brauche keine Zeit. |  | Das ist gut! Du hast die Bedeutung verstanden, aber 'nicht' steht falsch hier. | ✅ | ❌ | 1.5s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 18.6s |
| gemma4:latest | Ich habe nicht Zeit | none_detected | Sehr gut! Wie lange brauchst du für deine Hausaufgaben? | ✅ | ❌ | 9.9s |

### A2-possessive-agreement — A2 — Possessive article agreement

- **Learner:** `Das ist meine Hund`
- **Expected:** `Das ist mein Hund`
- **Already correct:** No
- **Note:** Hund is masculine nominative, so mein.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Das ist mein Hund | grammar | Gut gemacht! Remember: Nouns have genders – it’s important for articles. Wie heißt dein Haustier? | ✅ | ✅ | 16.3s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Der Hund gehört mir. | word_order | Sehr gut! Der Artikel muss sein. | ✅ | ❌ | 1.0s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Das ist mein Hund | vocabulary | Remember: possessive articles match gender of owned noun. | ✅ | ✅ | 15.9s |
| gemma4:latest | Das ist mein Hund | grammar |  | ✅ | ✅ | 15.9s |

### A2-comparative — A2 — Comparative adjective

- **Learner:** `Berlin ist großer als Hamburg`
- **Expected:** `Berlin ist größer als Hamburg`
- **Already correct:** No
- **Note:** Comparative of groß is größer.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Berlin ist größer als Hamburg | grammar | Sehr gut! Das Komparativ muss sich ändern. Wie findest du Berlin? | ✅ | ✅ | 14.4s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Berlin ist größer als Hamburg |  | Sehr gut! Das ist ein wichtiger Unterschied zwischen Adjektiven und Komparativ. | ✅ | ✅ | 2.0s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Berlin ist größer als Hamburg |  | Gute Idee! In Deutschland sind beide Städte groß. | ✅ | ✅ | 6.8s |
| gemma4:latest | Berlin ist größer als Hamburg | vocabulary |  | ✅ | ✅ | 14.5s |

### A2-akku-dat-confusion — A2 — Dative vs accusative with geben

- **Learner:** `Ich gebe ihm das Buch`
- **Expected:** `Ich gebe ihm das Buch`
- **Already correct:** Yes
- **Note:** Already correct: ihm (dative indirect object), das Buch (accusative direct object).

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich gebe ihm das Buch | none_detected | Sehr gut! Das ist richtig. Was liest er gern? | ✅ | ✅ | 12.9s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Er gibt mir den/das Buch. | word_order | Sehr gut! Das Verb steht jetzt richtig im Akkusativ. | ✅ | ❌ | 1.4s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Ich gebe ihm das Buch |  | Gute Grammatik! Weil 'Buch' neuter ist, braucht es 'das'. | ✅ | ❌ | 5.0s |
| gemma4:latest | (parse failed) |  |  | ❌ | ❌ | 14.9s |

### B1-subordinate-word-order — B1 — Subordinate clause word order

- **Learner:** `Ich weiß, dass er kommt heute`
- **Expected:** `Ich weiß, dass er heute kommt`
- **Already correct:** No
- **Note:** In a dass-clause the conjugated verb goes to the end.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich weiß, dass er heute kommt | word_order | Sehr gut! Achten Sie auf die Wortstellung im Relativsatz, ja? Was wird er heute machen? | ✅ | ✅ | 31.8s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Er kommt heute hierher. | word_order | Das ist richtig! Hier kommst du aber nicht hin - das Verb steht im Akkusativ: 'kommen' wird in der indirekten Rede mit dem Akkusativ ausgedrückt. Du sagst also: Er kommt *hier* her. | ✅ | ❌ | 3.8s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 15.4s |
| gemma4:latest | Ich weiß, dass er heute kommt. | word_order | Ich weiß, dass er heute kommt. | ✅ | ✅ | 18.1s |

### B1-adjective-ending — B1 — Adjective ending after ein

- **Learner:** `Ein groß Hund`
- **Expected:** `Ein großer Hund`
- **Already correct:** No
- **Note:** Mixed inflection: ein groß-er Hund (masculine nominative).

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ein großer Hund | grammar | Sehr gut! Adjektive müssen dekliniert werden, wenn sie vor einem Nomen stehen. Wie heißt dein Haustier? | ✅ | ✅ | 15.8s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | einen großen Hund | word_order | Gut! Aber 'groß' ist ein Adjektiv und muss mit einem Artikel stehen. | ✅ | ❌ | 1.0s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Ein großer Hund | grammar | Der Hund ist groß. | ✅ | ✅ | 5.3s |
| gemma4:latest | (parse failed) |  |  | ❌ | ❌ | 16.3s |

### B1-relative-clause — B1 — Relative clause word order

- **Learner:** `Der Mann, der dort steht, ist mein Lehrer`
- **Expected:** `Der Mann, der dort steht, ist mein Lehrer`
- **Already correct:** Yes
- **Note:** Already correct.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Der Mann, der dort steht, ist mein Lehrer | none_detected | Sehr gut! Das Relativpronomen 'der' passt hier perfekt. Was macht Ihr Lehrer? | ✅ | ✅ | 13.4s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Er, der dort steht, ist mein Lehrer | word_order | Sehr gut! Das Nomen im Subjekt steht immer in der Nominalform, nicht wie das Adjektiv da. | ✅ | ❌ | 2.0s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Der Mann, der dort steht, ist mein Lehrer | none_detected | Sehr gut! Weil das 'der' nach dem Komma anzeigt, bleibt die Reihenfolge korrekt. | ✅ | ✅ | 6.6s |
| gemma4:latest | (parse failed) |  |  | ❌ | ❌ | 13.9s |

### B1-passive-werden — B1 — Passive voice (werden + participle)

- **Learner:** `Das Haus wird gebaut`
- **Expected:** `Das Haus wird gebaut`
- **Already correct:** Yes
- **Note:** Already correct present passive.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Das Haus wird gebaut | none_detected | Sehr gut! Das Perfekt ist hier richtig verwendet. Was wurde zuerst gebaut? | ✅ | ✅ | 10.7s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | der haus wird gebaut | word_order | Gut gemacht! Der Haus ist falsch, es muss der sein. | ✅ | ❌ | 1.3s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 21.1s |
| gemma4:latest | Das Haus wird gebaut. |  | Sehr gut! Wie heißt das Gegenteil von 'bauen'? | ✅ | ❌ | 3.0s |

### B1-konjunktiv-ii — B1 — Konjunktiv II conditional

- **Learner:** `Wenn ich Zeit habe, würde ich kommen`
- **Expected:** `Wenn ich Zeit hätte, würde ich kommen`
- **Already correct:** No
- **Note:** Hypothetical conditional requires Konjunktiv II hätte.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Wenn ich Zeit habe, werde ich kommen | grammar | Sehr gut! Das ist fast richtig – wir benutzen aber 'werde', um eine Absicht auszudrücken. Was machst du gern an freien Tagen? | ✅ | ❌ | 19.2s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Ich komme, wenn ich Zeit habe. | word_order | Das ist gut! Das Wort 'kommen' steht immer im Infinitiv nach 'wenn'. | ✅ | ❌ | 1.7s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Wenn ich Zeit habe, komme ich nicht. | word_order | Nach 'wenn' kommen Satz mit Normalreihenfolge! | ✅ | ❌ | 4.5s |
| gemma4:latest | (parse failed) |  |  | ❌ | ❌ | 18.2s |

### B1-genitive — B1 — Genitive possession

- **Learner:** `Das Auto von mein Vater`
- **Expected:** `Das Auto meines Vaters`
- **Already correct:** No
- **Note:** Possession is expressed with genitive meines Vaters.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Das Auto meines Vaters | grammar | Sehr gut! Denken Sie daran: Nach 'von', brauchen wir den Genitiv. Wie heißt Ihr Vater? | ✅ | ✅ | 16.1s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 3.1s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Das Auto von meinem Vater | grammar | Gute Grammatik! Nach 'von' kommt der Dativ: mein → meinem. Besser: Das Auto von meinem Vater. | ✅ | ❌ | 6.8s |
| gemma4:latest | das Auto meines Vaters | general_correction | Das Auto meines Vaters | ✅ | ✅ | 17.6s |

### B1-two-way-prep-motion — B1 — Two-way preposition: motion accusative

- **Learner:** `Ich gehe in der Schule`
- **Expected:** `Ich gehe in die Schule`
- **Already correct:** No
- **Note:** gehen implies motion, so in + accusative (die Schule).

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich gehe zur Schule | grammar | Sehr gut! Wir benutzen Dativ nach 'gehen zu'. Wo gehst du heute zur Schule? | ✅ | ❌ | 17.1s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 2.5s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | (parse failed) |  |  | ❌ | ❌ | 13.7s |
| gemma4:latest | Ich gehe in die Schule | general_correction |  | ✅ | ✅ | 16.2s |

### B1-reflexive-verb — B1 — Reflexive verb agreement

- **Learner:** `Ich freue mich auf den Urlaub`
- **Expected:** `Ich freue mich auf den Urlaub`
- **Already correct:** Yes
- **Note:** Already correct: sich freuen auf + Akk.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich freue mich auf den Urlaub | none_detected | Sehr gut! Das ist perfekt, wirklich toll gemacht! Wie lange dauert dein Urlaub? | ✅ | ✅ | 12.1s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Ich freue mich auf *den* Urlaub |  | Super gut! Die Regel ist: Der/die/das wird zu dem/der/dem. Das macht den Unterschied zwischen Akkusativ und Dativ, wenn das Objekt direkt folgt. | ✅ | ❌ | 2.1s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Ich freue mich auf den Urlaub | grammar | Sehr gut! Du hast das Satzzeichen vergessen. | ✅ | ❌ | 5.1s |
| gemma4:latest | Ich freue mich auf den Urlaub | none_detected |  | ✅ | ✅ | 14.3s |

### B1-word-order-adverbs — B1 — Adverb word order (TeKaMoLo)

- **Learner:** `Ich fahre morgen mit dem Auto nach Berlin`
- **Expected:** `Ich fahre morgen mit dem Auto nach Berlin`
- **Already correct:** Yes
- **Note:** Already correct: time-manner-place.

| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |
|-------|-----------------|--------------|------------|------|---------:|--------:|
| jobautomation/OpenEuroLLM-German | Ich fahre morgen mit dem Auto nach Berlin | none_detected | Sehr gut! Das ist perfekt, alles richtig gemacht. Was wirst du in Berlin machen? | ✅ | ✅ | 12.6s |
| hf.co/jaigouk/smollm3-german-teacher:Q4_K_M | Ich fahre morgen mit dem Auto in Berlin an. | word_order | Sehr gut! Hier ist ein kleiner Tipp: 'nach' bedeutet, dass du dich bewegst und etwas erreichen willst. Also schreib es als Adverb am Satzanfang. | ✅ | ❌ | 2.5s |
| hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M | Ich fahre morgen mit dem Auto nach Berlin | none_detected | Gute Grammatik! Mit dem Auto fahren = by car.  | ✅ | ✅ | 4.9s |
| gemma4:latest | Ich fahre morgen mit dem Auto nach Berlin | none_detected | Das ist sehr gut! Wie kommst du normalerweise nach der Arbeit von hier? | ✅ | ✅ | 3.9s |

## Sample Unparseable Responses

These show why some models scored poorly on JSON adherence.

### hf.co/jaigouk/smollm3-german-teacher:Q4_K_M — A1-article-fem
```text
{"you_said":"Ich gehe zum Universität","correct_version":"Ich gehe zur Universität","explanation":"'zum' → 'zu + der = zu der',"tutor_says":"Das ist richtig! Du gehst jetzt zur Universiät.","tutor_says_en":"That's right. You're going to the university now.", "repeat_prompt":"Ich gehe zur Universität", "repeat_prompt_en":"I'm going to the university"}  [RETRY]  {"you_said":"Ich gehe zum Universität","correct_version":"Ich gehe zur Universität","mistake_type":"grammar"}
```

### hf.co/jaigouk/smollm3-german-teacher:Q4_K_M — A1-pronoun-acc
```text
{"you_said":"Kannst du mir verstehen?","correct_version":"Darf ich dich verstehen?","explanation":"Du hast 'mir' und 'dich' vertauscht.","tutor_says":"Das ist richtig! Du kannst mich verstehehen.",'tutor_says_en':"That's correct! You can understand me.","repeat_prompt":"Kannst du mir verstehen?",'mistake_type':'word_order'}  [RETRY]  {"you_said":"Kannst du mir verstehen?","correct_version":"Verstehst du mich?",'explanation':"You used 'mich' instead of 'mir'. With dative, you use the accusative f
```

### hf.co/jaigouk/smollm3-german-teacher:Q4_K_M — A1-article-masc-acc
```text
{"you_said":"Ich habe ein Hund","correct_version":"Ich habe einen Hund","explanation":"Kommas are not needed for singular articles.","tutor_says":"Das ist richtig! Die Komma bleibt weg bei 'einen' und anderen Substantiven im Nominativ.","repeat_prompt":"Ich habe einen Hund, das ist richtig!"}  Wait, no. The correct output format is:  {"you_said":"","correct_version":"","explanation":"","explanation_en":"","tutor_says":"","tutor_says_en":"","repeat_prompt":"","repeat_prompt_en":"","mistake_type":
```

### hf.co/jaigouk/smollm3-german-teacher:Q4_K_M — A1-word-order-time
```text
{"you_said":"Heute ich gehe zur Schule","correct_version":"Heute gehe ich zur Schule","explanation":"'ich gehe' → 'gehe ich', verb must stay at the end of clause.","tutor_says":"Gut! Das ist fast richtig. Die Verbposition muss am Ende stehen: 'Ich gehe heute zur Schule.'",'tutor_says_en":null,"repeat_prompt":"Heute gehe ich zur Schule","explanation_en":"The verb must stay at the end of a clause in German.", "correct_version_en":null, "mistake_type":"word_order"}  [RETRY]  {"you_said":"Heute ich 
```

### hf.co/jaigouk/smollm3-german-teacher:Q4_K_M — B1-genitive
```text
{"you_said":"Das Auto vom mein Vater","correct_version":"Das Auto meines Vaters","explanation":"Wrong preposition - 'von' is wrong here, use possessive case: des + dem", "tutor_says_en":"Sehr gut! Das ist fast richtig. Die Position von und das Possessivpronomen sind hier falsch.", "repeat_prompt":"Das Auto meines Vaters","explanation_en:"The preposition 'von' is wrong here; use the possessive form des + dem for possession, not der + vom", "tutor_says":"Sehr gut! Das ist fast richtig. Die Positio
```

### hf.co/jaigouk/smollm3-german-teacher:Q4_K_M — B1-two-way-prep-motion
```text
{"you_said":"Ich gehe in der Schule","correct_version":"Ich gehe zur Schule","explanation":""gehen"" uses accusative, not dative for location.","tutor_says":"Gut! Die richtige Form ist 'zur' für den Ort. Das ist eine Ausnahme.", "tutor_says_en":"Good! The correct form is 'to the school'. That's an exception.","repeat_prompt":"Ich gehe zur Schule","repeat_prompt_en":"I go to school"}  [RETRY]  {"you_said":"Ich gehe in der Schule","correct_version":"Ich gehe zur Schule","explanation":"","explanati
```

### hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M — A1-article-fem
```text
{"you_said":"Ich gehe zum Universitat","correct_version":"Ich gehe zur Universitat.","explanation":"Zur ist die richtige Präposition für feminin accusativ Nomen (Universität).","explanation_en":"'Zur' is correct for feminine accusative nouns like 'Universität'.","tutor_says":"Zur... nicht zum! Die Universität ist weiblich, also 'zur'.","tutor_says_en":"'Zur'  [RETRY]  {"you_said":"Ich gehe zum Universitat","correct_version":"Ich gehe zur Universtität","explanation":"\"Universtität\" (with two i'
```

### hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M — A1-plural-noun
```text
{"you_said":"Ich habe zwei Hund","correct_version":"Ich habe zwei Hunde.","explanation":"Plural accusative of der Hund is die Hunde. Quantities use plural form.","explanation_en":"The plural accusative article for masculine 'Hund' is 'die'. With quantity words like 'zwei', plural is required.","tutor_says":"Das ist fast richtig! Bei Mengen wie 'zwei' brauchst du das Plural-Artikel: die Hunde.","tutor_says_en":"Almost correct! For quantities like 'two', you use the plural article  [RETRY]  {"you_
```

## Observations & Recommendations

- **Correctness** is judged by fuzzy matching the returned `correct_version` against the expected minimum-change correction. Some failures are debatable (e.g. adding an article to a hobby sentence), while others are clear regressions (e.g. dropping a modal verb).
- **JSON OK** counts responses that could be parsed into the required schema after stripping think blocks and markdown fences. A single retry with a stricter JSON-only prompt was allowed per case; this retry helped `gemma4` and `qwen3` significantly.
- **German tutor_says** checks whether the spoken line contains German markers (umlauts/common words) and no obvious English words. Low scores often correlate with JSON parse failures.
- Latency includes model loading on the first call; warm calls are usually faster. OpenEuroLLM is the slowest but also the largest and most accurate on this benchmark.
- Models are evaluated one at a time to avoid GPU memory contention.

### Model-by-model notes

| Model | Strengths | Weaknesses |
|-------|-----------|------------|
| **OpenEuroLLM-German** | Best overall correction accuracy (25/30), strong A1/A2 performance, preserves learner meaning on every case, produces natural German tutor lines | Slowest (~15 s avg); occasionally over-corrects hobby sentences; can drop modal verbs in questions (mitigated in production by post-processing) |
| **smollm3-german-teacher** | Fastest (~2 s avg); basic A1 corrections work when JSON parses | Only 7/30 corrections match; frequent JSON syntax errors; rewrites sentences instead of minimum-change fixes; inconsistent modal-verb and hobby handling |
| **qwen3-4b-german-teacher** | Moderate speed; improved after JSON retry; handles some correct inputs well | Unstoppable `<think>` reasoning blocks cause many JSON failures; only 10/30 corrections match; some explanations are off-topic or wrong |
| **gemma4:latest** | Improved dramatically with the strict JSON retry (16/30 corrections match); decent B1 performance; good meaning preservation | Still below OpenEuroLLM on accuracy; some JSON failures remain; slower than smaller models |

### Recommendation

**Keep `jobautomation/OpenEuroLLM-German` as the default.** It is the only model that reliably produces minimum-change corrections across A1–B1 while preserving the learner's intended meaning. The speed penalty is the main drawback; address that separately via quantization, caching, or an optional remote-LLM fallback rather than sacrificing accuracy.

### Suggested next steps

1. **Speed optimization** — reduce context size, try a lower-quantization variant of OpenEuroLLM, or add a response cache for common corrections.
2. **Prompt/temperature tuning** — the modal-verb drop and hobby over-correction in OpenEuroLLM could be further reduced with stronger in-prompt examples or lower temperature.
3. **Production post-processing** — continue using the existing policies (modal-verb preservation, formality preservation, off-topic follow-up filtering) to clean up the remaining LLM errors.
4. **Optional remote fallback** — for users who need faster responses, allow an OpenAI/Anthropic API key to be used for grammar correction while keeping the local model as the offline default.
