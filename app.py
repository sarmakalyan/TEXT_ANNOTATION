from flask import Flask, render_template_string, request
from utils.annotation import annotate_text
from utils.statistics import compute_statistics

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Text Annotation Project</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
            color: #e0e0e0;
            min-height: 100vh;
        }
        .header {
            text-align: center;
            padding: 30px 20px 15px;
            background: rgba(255,255,255,0.05);
            border-bottom: 2px solid rgba(100, 100, 255, 0.3);
        }
        .header h1 {
            font-size: 2.2em;
            background: linear-gradient(90deg, #00d2ff, #7b2ff7);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 5px;
        }
        .header p { color: #aaa; font-size: 0.95em; }
        .container { max-width: 1200px; margin: 0 auto; padding: 25px 20px; }

        .input-section {
            background: rgba(255,255,255,0.06);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 16px;
            padding: 25px;
            margin-bottom: 25px;
        }
        .input-section label {
            display: block;
            font-size: 1.1em;
            font-weight: 600;
            margin-bottom: 10px;
            color: #c0c0ff;
        }
        textarea {
            width: 100%;
            height: 160px;
            padding: 14px;
            border-radius: 10px;
            border: 1px solid rgba(255,255,255,0.15);
            background: rgba(0,0,0,0.3);
            color: #fff;
            font-size: 1em;
            resize: vertical;
            outline: none;
            transition: border 0.3s;
        }
        textarea:focus { border-color: #7b2ff7; }
        .btn-row { display: flex; gap: 12px; margin-top: 15px; flex-wrap: wrap; }
        .btn {
            padding: 12px 30px;
            border: none;
            border-radius: 10px;
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .btn:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(0,0,0,0.3); }
        .btn-primary {
            background: linear-gradient(135deg, #7b2ff7, #00d2ff);
            color: #fff;
        }
        .btn-secondary {
            background: rgba(255,255,255,0.1);
            color: #ccc;
            border: 1px solid rgba(255,255,255,0.2);
        }

        .results { display: none; }
        .results.active { display: block; }

        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }
        @media (max-width: 768px) { .grid { grid-template-columns: 1fr; } }

        .card {
            background: rgba(255,255,255,0.06);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 14px;
            padding: 20px;
        }
        .card-full { grid-column: 1 / -1; }
        .card h3 {
            font-size: 1.1em;
            margin-bottom: 12px;
            padding-bottom: 8px;
            border-bottom: 1px solid rgba(255,255,255,0.1);
        }
        .card h3 span { font-size: 0.8em; color: #888; font-weight: 400; }

        .stat-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 12px; }
        .stat-box {
            text-align: center;
            padding: 15px 10px;
            background: rgba(255,255,255,0.04);
            border-radius: 10px;
        }
        .stat-box .num {
            font-size: 1.8em;
            font-weight: 700;
            background: linear-gradient(90deg, #00d2ff, #7b2ff7);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .stat-box .lbl { font-size: 0.8em; color: #999; margin-top: 4px; }

        .highlighted-text {
            line-height: 2;
            font-size: 1.05em;
            padding: 15px;
            background: rgba(0,0,0,0.2);
            border-radius: 10px;
            white-space: pre-wrap;
        }
        .sent-pos { background: rgba(0,200,80,0.25); padding: 2px 4px; border-radius: 4px; color: #6effb0; }
        .sent-neg { background: rgba(255,50,50,0.25); padding: 2px 4px; border-radius: 4px; color: #ff8a8a; }
        .sent-neu { color: #ccc; }
        .kw-highlight { border-bottom: 2px solid #ffd700; font-weight: 600; }

        .legend { display: flex; gap: 20px; margin-bottom: 12px; flex-wrap: wrap; }
        .legend-item { display: flex; align-items: center; gap: 6px; font-size: 0.85em; }
        .legend-dot { width: 12px; height: 12px; border-radius: 3px; }

        .tag-list { display: flex; flex-wrap: wrap; gap: 8px; }
        .tag {
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 0.85em;
            background: rgba(123, 47, 247, 0.2);
            border: 1px solid rgba(123, 47, 247, 0.3);
        }
        .tag .count { font-weight: 700; color: #00d2ff; }

        .keyword-bar {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 8px;
        }
        .keyword-bar .kw-name { width: 120px; font-size: 0.9em; text-align: right; }
        .keyword-bar .bar-bg {
            flex: 1;
            height: 22px;
            background: rgba(255,255,255,0.05);
            border-radius: 6px;
            overflow: hidden;
        }
        .keyword-bar .bar-fill {
            height: 100%;
            background: linear-gradient(90deg, #7b2ff7, #00d2ff);
            border-radius: 6px;
            display: flex;
            align-items: center;
            padding-left: 8px;
            font-size: 0.75em;
            font-weight: 600;
            color: #fff;
            min-width: 30px;
        }

        .sentiment-badge {
            display: inline-block;
            padding: 6px 18px;
            border-radius: 20px;
            font-weight: 700;
            font-size: 1.1em;
        }
        .badge-positive { background: rgba(0,200,80,0.2); color: #6effb0; border: 1px solid rgba(0,200,80,0.3); }
        .badge-negative { background: rgba(255,50,50,0.2); color: #ff8a8a; border: 1px solid rgba(255,50,50,0.3); }
        .badge-neutral { background: rgba(200,200,200,0.15); color: #ccc; border: 1px solid rgba(200,200,200,0.2); }

        .sentiment-bar-container { margin-top: 10px; }
        .sentiment-bar-bg {
            width: 100%;
            height: 28px;
            background: rgba(255,255,255,0.05);
            border-radius: 8px;
            overflow: hidden;
            display: flex;
        }
        .sentiment-bar-pos { background: rgba(0,200,80,0.5); height: 100%; }
        .sentiment-bar-neg { background: rgba(255,50,50,0.5); height: 100%; }
        .sentiment-bar-neu { background: rgba(200,200,200,0.2); height: 100%; }

        .entity-tag {
            display: inline-block;
            margin: 3px;
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 0.85em;
        }
        .entity-person { background: rgba(255,165,0,0.2); border: 1px solid rgba(255,165,0,0.3); color: #ffb347; }
        .entity-location { background: rgba(0,200,200,0.2); border: 1px solid rgba(0,200,200,0.3); color: #6effff; }
        .entity-org { background: rgba(200,100,255,0.2); border: 1px solid rgba(200,100,255,0.3); color: #d4a0ff; }

        table { width: 100%; border-collapse: collapse; font-size: 0.9em; }
        th { text-align: left; padding: 8px 10px; border-bottom: 2px solid rgba(255,255,255,0.1); color: #aaa; }
        td { padding: 7px 10px; border-bottom: 1px solid rgba(255,255,255,0.05); }
        tr:hover td { background: rgba(255,255,255,0.03); }

        .pos-tag-badge {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.8em;
            font-family: monospace;
        }
        .pos-noun { background: rgba(0,200,80,0.2); color: #6effb0; }
        .pos-verb { background: rgba(255,100,100,0.2); color: #ffaaaa; }
        .pos-adj { background: rgba(0,150,255,0.2); color: #80ccff; }
        .pos-adv { background: rgba(255,200,0,0.2); color: #ffdd66; }
        .pos-other { background: rgba(200,200,200,0.1); color: #bbb; }

        .example-texts { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
        .example-btn {
            padding: 6px 14px;
            border-radius: 8px;
            border: 1px solid rgba(255,255,255,0.15);
            background: rgba(255,255,255,0.05);
            color: #bbb;
            font-size: 0.85em;
            cursor: pointer;
            transition: background 0.2s;
        }
        .example-btn:hover { background: rgba(123,47,247,0.3); color: #fff; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Text Annotation Project</h1>
        <p>NLP-based text analysis: Sentiment, POS Tagging, Keywords & Named Entity Recognition</p>
    </div>

    <div class="container">
        <div class="input-section">
            <label for="inputText">Enter Text to Annotate</label>
            <textarea id="inputText" placeholder="Type or paste your text here...">{{ text if text else '' }}</textarea>
            <div class="btn-row">
                <button class="btn btn-primary" onclick="analyzeText()">Analyze Text</button>
                <button class="btn btn-secondary" onclick="clearAll()">Clear</button>
            </div>
            <div class="example-texts">
                <span style="color:#888; font-size:0.85em;">Try:</span>
                <button class="example-btn" onclick="loadExample(0)">Positive Review</button>
                <button class="example-btn" onclick="loadExample(1)">Negative Review</button>
                <button class="example-btn" onclick="loadExample(2)">News Article</button>
                <button class="example-btn" onclick="loadExample(3)">Mixed Sentiment</button>
            </div>
        </div>

        <div class="results" id="results">
            <div class="card card-full" style="margin-bottom:20px;">
                <h3>Annotated Text <span>- color-coded by sentiment & keywords</span></h3>
                <div class="legend">
                    <div class="legend-item"><div class="legend-dot" style="background:rgba(0,200,80,0.5);"></div> Positive</div>
                    <div class="legend-item"><div class="legend-dot" style="background:rgba(255,50,50,0.5);"></div> Negative</div>
                    <div class="legend-item"><div class="legend-dot" style="background:rgba(200,200,200,0.2);"></div> Neutral</div>
                    <div class="legend-item"><div class="legend-dot" style="border-bottom:2px solid #ffd700;"></div> Keyword</div>
                </div>
                <div class="highlighted-text" id="highlightedText"></div>
            </div>

            <div class="grid">
                <div class="card">
                    <h3>Statistics</h3>
                    <div class="stat-grid" id="statsGrid"></div>
                </div>

                <div class="card">
                    <h3>Overall Sentiment</h3>
                    <div id="sentimentResult"></div>
                </div>

                <div class="card">
                    <h3>Keywords <span>- TF-IDF extracted</span></h3>
                    <div id="keywordsResult"></div>
                </div>

                <div class="card">
                    <h3>Named Entities</h3>
                    <div id="entitiesResult"></div>
                </div>

                <div class="card card-full">
                    <h3>POS Tag Distribution</h3>
                    <div id="posResult"></div>
                </div>

                <div class="card card-full">
                    <h3>Word-level POS Tags</h3>
                    <div id="posTagsResult" style="max-height:300px; overflow-y:auto;"></div>
                </div>

                <div class="card card-full">
                    <h3>Sentence Analysis</h3>
                    <div id="sentenceResult" style="overflow-x:auto;"></div>
                </div>
            </div>
        </div>
    </div>

    <script>
    const examples = [
        "The movie was absolutely wonderful and amazing. The acting was brilliant and the story was beautifully written. I loved every moment of it. The director did an excellent job bringing this fantastic screenplay to life.",
        "This restaurant was terrible. The food was cold, the service was horrible, and the waiter was extremely rude. I will never go back again. It was a complete waste of money and time. Very disappointing experience.",
        "The president announced a new policy today in Washington. Google and Microsoft are competing in the artificial intelligence market. The university of Oxford published a remarkable research paper on climate change. Dr. Smith from Harvard presented the findings.",
        "The weather was beautiful in the morning but turned horrible in the afternoon. I was happy to go out but the terrible traffic ruined my mood. The park was lovely yet crowded. Some parts of the day were amazing while others were simply awful."
    ];

    function loadExample(i) {
        document.getElementById('inputText').value = examples[i];
    }

    function clearAll() {
        document.getElementById('inputText').value = '';
        document.getElementById('results').classList.remove('active');
    }

    async function analyzeText() {
        const text = document.getElementById('inputText').value.trim();
        if (!text) { alert('Please enter some text to analyze.'); return; }

        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                headers: {'Content-Type': 'application/x-www-form-urlencoded'},
                body: 'text=' + encodeURIComponent(text)
            });
            const data = await response.json();
            displayResults(data);
        } catch (e) {
            alert('Error analyzing text: ' + e.message);
        }
    }

    function displayResults(data) {
        document.getElementById('results').classList.add('active');
        document.getElementById('highlightedText').innerHTML = data.highlighted_text;

        const stats = data.statistics;
        document.getElementById('statsGrid').innerHTML = `
            <div class="stat-box"><div class="num">${stats.total_words}</div><div class="lbl">Words</div></div>
            <div class="stat-box"><div class="num">${stats.total_sentences}</div><div class="lbl">Sentences</div></div>
            <div class="stat-box"><div class="num">${stats.total_characters}</div><div class="lbl">Characters</div></div>
            <div class="stat-box"><div class="num">${stats.avg_sentence_length}</div><div class="lbl">Avg Words/Sent</div></div>
            <div class="stat-box"><div class="num">${stats.avg_word_length}</div><div class="lbl">Avg Word Length</div></div>
            <div class="stat-box"><div class="num">${stats.keywords_count}</div><div class="lbl">Keywords</div></div>
        `;

        const s = data.sentiment;
        const badgeClass = s.label === 'Positive' ? 'badge-positive' : s.label === 'Negative' ? 'badge-negative' : 'badge-neutral';
        const sentBySent = stats.sentiment_by_sentence;
        const totalSent = sentBySent.Positive + sentBySent.Negative + sentBySent.Neutral || 1;
        document.getElementById('sentimentResult').innerHTML = `
            <div style="text-align:center; margin-bottom:15px;">
                <div class="sentiment-badge ${badgeClass}">${s.label}</div>
                <div style="margin-top:8px; color:#888;">Score: ${s.score}</div>
            </div>
            <div class="sentiment-bar-container">
                <div class="sentiment-bar-bg">
                    <div class="sentiment-bar-pos" style="width:${(sentBySent.Positive/totalSent)*100}%" title="Positive: ${sentBySent.Positive}"></div>
                    <div class="sentiment-bar-neg" style="width:${(sentBySent.Negative/totalSent)*100}%" title="Negative: ${sentBySent.Negative}"></div>
                    <div class="sentiment-bar-neu" style="width:${(sentBySent.Neutral/totalSent)*100}%" title="Neutral: ${sentBySent.Neutral}"></div>
                </div>
            </div>
            <div style="display:flex; justify-content:space-between; font-size:0.8em; color:#888; margin-top:5px;">
                <span>Pos: ${sentBySent.Positive}</span><span>Neg: ${sentBySent.Negative}</span><span>Neu: ${sentBySent.Neutral}</span>
            </div>
            ${s.positive_words.length ? '<div style="margin-top:10px; font-size:0.85em;"><span style="color:#6effb0;">+ </span>' + s.positive_words.join(', ') + '</div>' : ''}
            ${s.negative_words.length ? '<div style="margin-top:5px; font-size:0.85em;"><span style="color:#ff8a8a;">- </span>' + s.negative_words.join(', ') + '</div>' : ''}
        `;

        const kws = data.keywords;
        if (kws.length) {
            const maxScore = kws[0].score;
            document.getElementById('keywordsResult').innerHTML = kws.map(k => `
                <div class="keyword-bar">
                    <div class="kw-name">${k.keyword}</div>
                    <div class="bar-bg">
                        <div class="bar-fill" style="width:${(k.score/maxScore)*100}%">${k.score}</div>
                    </div>
                </div>
            `).join('');
        } else {
            document.getElementById('keywordsResult').innerHTML = '<p style="color:#888;">No significant keywords found.</p>';
        }

        const ents = data.entities;
        let entHtml = '';
        const hasEnts = ents.PERSON.length || ents.LOCATION.length || ents.ORGANIZATION.length;
        if (hasEnts) {
            if (ents.PERSON.length) entHtml += '<div style="margin-bottom:8px;"><strong style="color:#ffb347;">Persons:</strong> ' + ents.PERSON.map(e => '<span class="entity-tag entity-person">' + e + '</span>').join('') + '</div>';
            if (ents.LOCATION.length) entHtml += '<div style="margin-bottom:8px;"><strong style="color:#6effff;">Locations:</strong> ' + ents.LOCATION.map(e => '<span class="entity-tag entity-location">' + e + '</span>').join('') + '</div>';
            if (ents.ORGANIZATION.length) entHtml += '<div style="margin-bottom:8px;"><strong style="color:#d4a0ff;">Organizations:</strong> ' + ents.ORGANIZATION.map(e => '<span class="entity-tag entity-org">' + e + '</span>').join('') + '</div>';
        } else {
            entHtml = '<p style="color:#888;">No named entities detected.</p>';
        }
        document.getElementById('entitiesResult').innerHTML = entHtml;

        const posDist = data.pos_distribution;
        if (posDist.length) {
            const maxCount = posDist[0].count;
            document.getElementById('posResult').innerHTML = posDist.map(p => {
                let cls = 'pos-other';
                if (p.tag.startsWith('NN')) cls = 'pos-noun';
                else if (p.tag.startsWith('VB')) cls = 'pos-verb';
                else if (p.tag.startsWith('JJ')) cls = 'pos-adj';
                else if (p.tag.startsWith('RB')) cls = 'pos-adv';
                return `
                    <div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">
                        <span class="pos-tag-badge ${cls}" style="width:45px; text-align:center;">${p.tag}</span>
                        <span style="width:140px; font-size:0.85em;">${p.label}</span>
                        <div style="flex:1; height:18px; background:rgba(255,255,255,0.05); border-radius:4px; overflow:hidden;">
                            <div style="height:100%; width:${(p.count/maxCount)*100}%; background:linear-gradient(90deg, #7b2ff7, #00d2ff); border-radius:4px;"></div>
                        </div>
                        <span style="font-size:0.85em; width:50px; text-align:right;">${p.count} (${p.percentage}%)</span>
                    </div>
                `;
            }).join('');
        }

        const posTags = data.pos_tags;
        if (posTags.length) {
            let tableHtml = '<table><thead><tr><th>Word</th><th>POS Tag</th><th>Description</th></tr></thead><tbody>';
            const tagLabels = {
                'NN': 'Noun (singular)', 'NNS': 'Noun (plural)', 'NNP': 'Proper Noun',
                'VB': 'Verb (base)', 'VBD': 'Verb (past)', 'VBG': 'Verb (gerund)',
                'VBN': 'Verb (p.p.)', 'VBP': 'Verb (present)', 'VBZ': 'Verb (3rd)',
                'JJ': 'Adjective', 'RB': 'Adverb', 'DT': 'Determiner',
                'IN': 'Preposition', 'CC': 'Conjunction', 'PRP': 'Pronoun',
                'MD': 'Modal', 'CD': 'Number'
            };
            posTags.forEach(p => {
                let cls = 'pos-other';
                if (p.tag.startsWith('NN')) cls = 'pos-noun';
                else if (p.tag.startsWith('VB')) cls = 'pos-verb';
                else if (p.tag.startsWith('JJ')) cls = 'pos-adj';
                else if (p.tag.startsWith('RB')) cls = 'pos-adv';
                tableHtml += `<tr><td>${p.word}</td><td><span class="pos-tag-badge ${cls}">${p.tag}</span></td><td>${tagLabels[p.tag] || p.tag}</td></tr>`;
            });
            tableHtml += '</tbody></table>';
            document.getElementById('posTagsResult').innerHTML = tableHtml;
        }

        const sents = data.sentences;
        if (sents.length) {
            let sHtml = '<table><thead><tr><th>#</th><th>Sentence</th><th>Words</th><th>Sentiment</th><th>Score</th></tr></thead><tbody>';
            sents.forEach((s, i) => {
                const bClass = s.sentiment === 'Positive' ? 'badge-positive' : s.sentiment === 'Negative' ? 'badge-negative' : 'badge-neutral';
                sHtml += `<tr><td>${i+1}</td><td style="max-width:500px;">${s.text}</td><td>${s.word_count}</td><td><span class="sentiment-badge ${bClass}" style="padding:2px 10px; font-size:0.8em;">${s.sentiment}</span></td><td>${s.sentiment_score}</td></tr>`;
            });
            sHtml += '</tbody></table>';
            document.getElementById('sentenceResult').innerHTML = sHtml;
        }

        document.getElementById('results').scrollIntoView({ behavior: 'smooth' });
    }
    </script>
</body>
</html>
"""


@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route('/analyze', methods=['POST'])
def analyze():
    text = request.form.get('text', '')
    if not text.strip():
        return {"error": "No text provided"}, 400

    result = annotate_text(text)
    stats = compute_statistics(result)

    return {
        "highlighted_text": result["highlighted_text"],
        "preprocessing": result["preprocessing"],
        "pos_tags": result["pos_tags"],
        "pos_distribution": result["pos_distribution"],
        "keywords": result["keywords"],
        "entities": result["entities"],
        "sentiment": result["sentiment"],
        "word_sentiments": result["word_sentiments"],
        "sentences": result["sentences"],
        "statistics": stats,
    }


if __name__ == '__main__':
    app.run(debug=True, port=5000)
