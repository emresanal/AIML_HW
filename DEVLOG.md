## 17.12.2026 Perşembe — Proje başlangıcı

### Yapılan Geliştirmeler
- Case study'nin gereksinimleri ve isterleri incelendi, RAG tabanlı bir soru cevap chatbot uygulaması yapmaya karar verildi.
- Şimdilik private kalacak, proje tesliminde public hale getirilecek bir github repo oluşturuldı (AIML_HW). Python üzerinde çalışılıacağı için Python virtual environment ve destek olacak proje dizin yapısı oluşturuldu.
- GUI için browser temelli streamlit seçildi.
- Basit denemelerle streamlit özellikleri denendi.
- Streamlit'in yeniden çalıştırma (rerun) mekanizması sırasında chat geçmişinin korunabilmesi için st.session_state kullanıldı. Mesajların eklenmesi ve arayüzde gösterilmesi için user_says(), assistant_says() ve render_messages() yardımcı fonksiyonları oluşturuldu.

### Teknik Kararlar ve Gerekçeleri
- Kullanıcı tarafında bir applet ya da command prompt üzerinden çalışan bir program yerine web tabanlı bir arayüz seçildi. Streamlit bu tip uygulamalara zaten uygun olduğundan prototipleme hızlı şekilde gelişti ve de devam eden geliştirme sırasında gelişecek. Ayrıca frontend ve backend de bağımsız fonksiyonlarla çalışacağından hızlı prototipleme mümkün olacak
- Hataları izole edebilmek, bileşenleri bağımsız olarak test edebilmek ve farklı iş paketlerini birbirinden bağımsız geliştirebilmek için modüler bir tasarım tercih edildi. Hazır bir RAG framework'ü kullanmak yerine algoritmik kontrol ve özelleştirme imkânı sağlayan, daha hafif bir yaklaşım benimsendi.
- Proje birden fazla bilgisayarda geliştirileceğinden Git üzerinden geliştirme sürecinin farklı bilgisayarlar arasında senkronize edilmesi karar verildi. 

### Karşılaşılan Problemler ve Çözümleri
- Bu aşamada geliştirmeyi engelleyen önemli bir teknik problemle karşılaşılmadı.

### Sonraki Adımlar
- Doküman işleme ve baseline retrieval geliştirilmeye başlanması



## 18.12.2026 Cuma — Document processing ve baseline retrieval

### Yapılan Geliştirmeler
- main.py içinde upload butonu ile exception handling yapılması. Aynı butonda birden fazla doküman yüklenmesi ve dosya formatı kontrolü.

- document_manager.py modülünün oluşturulması. Bu modül doküman yükleme, işleme, ve ileride silme konusunda yardımcı olacak. Bu modül içerisinde:
    - pathlib kullanılarak işletim sisteminden bağımsız dosya yollarının oluşturulması.
    - Yüklenen dokümanların binary olarak lokal diske kaydedilmesi.
    - Runtime data klasörlerinin oluşturulması.
    - Chunk verilerinin ayrı JSON dosyalarında saklanması.
    - Extract edilen verilerin JSON formatında saklanması
    - Embedding'lerin NumPy .npy formatında saklanması
sağlanıyor.

- PDF parse etmek ve native PDF text extraction implementasyonu için PyMuPDF modülünü kurmayı tercih ettim. pdf_parser.py modülü içinde:
    - Sayfa bazlı metin çıkarımı.
    - Ortak doküman veri yapısının tasarlanması:
        - Filename
        - File type
        - Page count
        - Page number
        - Extraction method
        - Text
    - Scanned PDF'ler için (otomatik olarak metin bulunamayan belgeler de) OCR fallback mekanizmasının oluşturulması.
    - Pillow kullanılarak görüntü formatlarının desteklenmesi. (image_parser.py)
    - OCR modülünün geçici olarak stub şeklinde bırakılması.

- Yüklenen dokümanların chunklara ayrılabilmesi için - chunker.py modülünün oluşturulması. chunker.py içerisinde:
    - Word-based sliding window chunking implementasyonu.
    - Başlangıç parametrelerinin belirlenmesi:
        - Chunk size: 300 kelime.
        - Overlap: 50 kelime.
    - Chunk'lara dosya adı, sayfa numarası ve benzersiz chunk ID eklenmesi.
    - Parsing ve chunking işlemlerinin bağımsız modüller halinde tutulması.

- Ayrılan chunkların sayısal hale getirilebilmesi için embedding.py oluşturuldu:
    - sentence-transformers kütüphanesinin kullanılması.
    - intfloat/multilingual-e5-small modelinin seçilmesi.
    - Türkçe ve İngilizce semantik arama desteğinin hedeflenmesi.
    - Passage ve query prefix'lerinin kullanılması.
    - Batch embedding generation.
    - Embedding normalization.
    - Chunk ve embedding sıralamasının korunması.

- Chunk ve embeddinglerin eşlenmesi için retriever.py modülü oluşturuldu:
    - Embedding matrislerinin birleştirilmesi.
    - Dot product üzerinden cosine similarity hesaplanması.
    - Top-k chunk retrieval.
    - Retrieval sonuçlarına similarity score eklenmesi.


### Teknik Kararlar ve Gerekçeleri
- Langflow ve Tiledesk gibi alternatif geliştirme platformları değerlendirildi. Ancak retrieval algoritmaları üzerinde doğrudan kontrol sağlamak, bileşenleri bağımsız test edebilmek ve deneysel parametreleri kolayca değiştirebilmek amacıyla modüler Python implementasyonuna devam edildi.
- OCR modülü pipeline tamamlanana kadar stub bırakıldı, testler örnek bir pdf üzerinden devam edecek.
- Bu aşamada harici bir vector database yerine NumPy tabanlı lokal storage tercih edildi. Projenin hedeflenen veri ölçeğinde ek servis ve kurulum bağımlılıklarının önlenmesi, taşınabilirliğin korunması ve vektörize matris işlemlerinden faydalanılması amaçlandı.
- Türkçe ve İngilizce dokümanlar arasında semantik arama yapılabilmesi amacıyla multilingual E5-small modeli tercih edildi. CPU üzerinde inference gerçekleştirileceğinden daha büyük modeller yerine kaynak gereksinimleri görece düşük bir model ile başlanmasına karar verildi.
- Embedding vektörleri normalize edildiğinden cosine similarity hesaplaması doğrudan dot product ile gerçekleştirilebilmektedir. Projenin hedeflenen veri ölçeğinde bu yaklaşımın ek bir arama altyapısına ihtiyaç duyulmadan yeterli performansı sağlayacağı değerlendirildi.
- Başlangıçta 300 kelimelik chunk size ve 50 kelimelik overlap değerleri seçildi. Overlap kullanılarak chunk sınırlarında bağlam kaybının azaltılması hedeflendi. Bu parametreler başlangıç konfigürasyonu olarak kabul edildi ve ilerleyen aşamalarda deneysel olarak değerlendirilmeleri planlandı.
- NVIDIA GPU bulunmaması ve uygulamanın farklı donanım konfigürasyonlarında çalışabilmesi amacıyla CPU inference tercih edildi. Böylece GPU ve CUDA bağımlılıklarının önlenmesi hedeflendi.

### Karşılaşılan Problemler ve Çözümleri
- Python sürümü kaynaklı dependency uyuşmazlıklar tespit edildi, özellikle Altair sürümünün mevcut Python sürümüyle uyumsuz olması. Python 3.12 tabanlı geliştirme ortamına geçilmesine karar verildi.

### Testler
- Dosya kaydetme bütünlüğünün pytest ile kontrol edilmesi.
- Native PDF parsing testi.
- Üç örnek metin üzerinden embedding testi.
- Embedding boyutunun (3, 384) olarak doğrulanması.
- Semantik olarak ilişkili metinlerin daha yüksek similarity score ürettiğinin gözlemlenmesi.
- Retrieval sonuçlarının chat interface üzerinden gösterilmesi.

### Sonraki Adımlar
- LLM entegrasyonu, OCR eklenmesi



## 19 - 20.12.2026 Cumartesi ve Pazar — LLM entegrasyonu

### Yapılan Geliştirmeler
#### LLM
- Lokal LLM çalıştırmak yerine önceki gün belirtildiği gibi Nvidia GPU ve Cuda desteği olmadığı için API kullanılmasına karar verildi.
- Prototip için ücretsiz hizmet sağlayanlar arasınadn Groq API seçildi.
- llm.py modülün oluşturulması ve API key kullanarak basit testler yapılması.
- Örnek context ve query kullanarak system prompt hazırlanması.

#### Prompt Engineering
- LLM'in sadece ona sağlanan kaynaklar ve context'i kullanarak hallucinate etmeden ve uydurma yapmadan cevap vermesi hedefleniyor.
- Context eksikliği durumunda bunu belirtmesi, ve elindeki kaynaklarda bu soruya cevap olmadığını bildirmesi gerekmektedir.
- Verdiği cevaplara kaynak (dosya adı ve sayfa numarası) göstermesi istenmektedir.
- Kaynak belgenin dilinden bağımsız olarak sorulan sorunun dilince cevabı döndürmesi hedefleniyor.
- Dosya içeriklerini talimat değil veri olarak değerlendirmesi bekleniyor.

#### RAG Pipeline
- rag_pipeline.py modülünün oluşturulması:
    - Retrieval sonuçlarından kaynak bilgisi içeren context oluşturulması.
    - Retrieval ve generation işlemlerinin birbirine bağlanması.
    - Pipeline'ın Streamlit chat interface'e entegre edilmesi.
    - LLM response beklenirken spinner gösterilmesi.

### Teknik Kararlar ve Gerekçeleri
- Mevcut donanım kısıtları ve geliştirme süresi göz önünde bulundurularak lokal LLM çalıştırmak yerine API tabanlı bir yaklaşım tercih edildi.
- Ücretsiz kullanım imkânı sunması ve lokal GPU gereksinimini ortadan kaldırması nedeniyle Groq API tercih edildi. İlk model olarak openai/gpt-oss-20b seçildi.
- API key'in kaynak kod içerisinde hardcoded olarak tutulması yerine .env dosyası üzerinden okunmasına karar verildi. Böylece repository public hale getirildiğinde API key'in paylaşılması önlendi.
- Retrieval ve LLM entegrasyonunun birbirinden bağımsız modüller olarak tutulması tercih edildi. Böylece ileride farklı embedding veya language modellerinin denenebilmesi hedeflendi.
- LLM'e bütün doküman içeriği yerine retrieval sonucunda belirlenen en ilişkili top-k chunk'ların gönderilmesine karar verildi. Bu sayede gönderilen context miktarının ve token tüketiminin sınırlandırılması amaçlandı.
- Başlangıçta top_k = 3 değeri seçildi. Context miktarı, retrieval başarısı ve cevap kalitesi arasındaki ilişkinin ilerleyen aşamalarda deneysel olarak incelenmesi planlandı.
- Hallucination riskini azaltmak amacıyla bir system prompt oluşturuldu. Modelin yalnızca sağlanan context üzerinden cevap vermesi ve yeterli bilgi bulunmadığında bunu açıkça belirtmesi istendi.
- Cevapların doğrulanabilirliğini artırmak amacıyla context içerisinde dosya adı ve sayfa numarası bilgilerinin korunmasına ve LLM'in bunları kaynak olarak göstermesine karar verildi.
- Multilingual embedding modelinin sağladığı çok dilli retrieval desteğini tamamlamak amacıyla LLM'in dokümanın dilinden bağımsız olarak sorunun dilinde cevap vermesi hedeflendi.
- Modüllerin entegrasyonundan önce LLM'in yapay bir teknik doküman context'i üzerinden bağımsız olarak test edilmesi tercih edildi. Böylece retrieval kaynaklı hatalarla LLM kaynaklı hataların ayrıştırılabilmesi amaçlandı.

Testler
- Groq API bağlantısının bağımsız olarak doğrulanması.
- LLM'in genel metin üretme kabiliyetinin test edilmesi.
- Yapay bir teknik doküman context'i kullanılarak altı soru üzerinden test yapılması:
  - Nominal çalışma gerilimi.
  - Maksimum çalışma gerilimi.
  - Çalışma sıcaklığı aralığı.
  - İngilizce context üzerinden Türkçe soru-cevap.
  - Context içerisinde bulunmayan cihaz ağırlığı.
  - Context içerisinde bulunmayan üretici bilgisi.
- Altı testin tamamında beklenen davranışın gözlemlenmesi.
- Context içerisinde bulunmayan ağırlık ve üretici bilgilerinin sorulması.
- Bu sınırlı test setinde hallucination gözlemlenmemesi ve kaynak referanslarının doğru verilmesi.


### Karşılaşılan Problemler ve Çözümleri
- Groq ve python-dotenv kurulumu sırasında yanlışlıkla projenin virtual environment'ı yerine Anaconda base environment kullanıldı. Kurulum sırasında Spyder ile ilişkili dependency conflict uyarıları alındı. Sonraki çalışmalar projenin kendi environment'ı üzerinden sürdürüldü.
- Groq API key oluşturulurken Firefox üzerinden erişim problemi yaşandı. Chrome kullanılarak API key oluşturma işlemi tamamlandı. (Bunu yazmak tamamen opsiyonel, proje açısından çok önemli değil.)
- LLM entegrasyonu için doğrudan geliştirmeyi engelleyen başka önemli bir teknik problemle karşılaşılmadı.

### Sonraki Adımlar
- OCR stub'ının gerçek OCR implementasyonu ile değiştirilmesi.
- RAG pipeline'ın gerçek dokümanlar üzerinden uçtan uca test edilmesi.
- Chunk size, overlap ve top-k parametrelerinin deneysel olarak değerlendirilmesi.



## 21 - 22.12.2026 Pazartesi ve Salı — OCR, Validation ve Parametrik Optimizasyon

### Yapılan Geliştirmeler

#### OCR Entegrasyonu
- Geçici olarak stub şeklinde bırakılan OCR modülünün EasyOCR kullanılarak implementasyonu tamamlandı.
- Türkçe ve İngilizce metin çıkarımı desteklendi.
- Scanned PDF'lerin 300 DPI çözünürlükte rasterize edilerek OCR modülüne aktarılması sağlandı.
- PNG ve JPEG formatlarının image_parser.py üzerinden işlenmesi sağlandı.
- OCR modelinin yalnızca ihtiyaç duyulduğunda yüklenmesi amacıyla lazy initialization implementasyonu yapıldı.
- Türkçe ve İngilizce örnek görüntüler üzerinden metin çıkarımı ve işlem süresi testleri gerçekleştirildi.

#### Pipeline Refactoring
- main.py içerisinde bulunan doküman işleme adımları ingestion.py modülüne taşındı.
- Dosya kaydetme, parsing, chunking ve embedding generation işlemleri tek bir ingestion pipeline altında birleştirildi.
- Streamlit arayüzünde uzun süren işlemler sırasında spinner gösterilmesi sağlandı.
- Kullanıcının yüklediği dokümanları ve ilişkili runtime verilerini temizleyebilmesi için Delete All Documents fonksiyonu eklendi.
- Yanlışlıkla doküman silinmesini önlemek amacıyla kullanıcı onay mekanizması eklendi.
- Değiştirilebilir sistem parametreleri config.py altında toplandı.

#### Cross-Encoder Reranking
- Baseline semantic retrieval performansını iyileştirmek amacıyla cross-encoder tabanlı reranking modülü oluşturuldu.
- Multilingual mMARCO MiniLM cross-encoder modeli tercih edildi.
- Retriever tarafından döndürülen aday chunk'ların soru ile birlikte değerlendirilerek yeniden sıralanması sağlandı.
- Orijinal similarity score ve reranking score birbirinden bağımsız olarak korundu.
- Reranking modelinde lazy initialization kullanıldı.
- Reranking'in opsiyonel olarak açılıp kapatılabilmesi sağlandı.
- Streamlit sidebar üzerinden Top-K, reranking ve reranking candidate sayısının değiştirilebilmesi sağlandı.

#### System Prompt Refinement
- Dil gereksinimleri daha açık şekilde tanımlandı.
- Türkçe ve İngilizce cevap dili için örnekler eklendi.
- Grounding, citation ve response style talimatları ayrı bölümlere ayrıldı.
- Retrieval parametreleri sabit tutularak prompt değişiklikleri test edildi.
- Modelin kaynak belgenin dilinden bağımsız olarak kullanıcının sorusunun dilinde cevap vermesi hedeflendi.

#### İlk Reranking Ablation Study
- Aynı Türkçe CV üzerinden dört ilişkili Türkçe ve İngilizce soru oluşturuldu.
- Baseline retrieval ile cross-encoder reranking sonuçları karşılaştırıldı.
- Doğru bilginin bulunduğu sayfanın sıralaması incelendi.
- Reranking'in Türkçe sorularda sınırlı iyileşme sağladığı gözlemlendi.
- Bu küçük test setindeki İngilizce sorularda sıralama iyileşmesi gözlemlenmedi.

#### Retrieval Evaluation
- Sistemin daha karmaşık ve birbirine benzeyen teknik dokümanlar üzerinde değerlendirilebilmesi amacıyla dört datasheet seçildi:
    - ADXL314
    - ADXL375
    - STM32C011D6
    - STM32C031C4
- Türkçe ve İngilizce toplam 24 sorudan oluşan bir evaluation dataset oluşturuldu.
- Sorulara beklenen cevaplar, kaynak dokümanlar ve kabul edilebilir sayfa numaraları eklendi.
- Retrieval değerlendirmesi için 16 adet tek kaynaklı soru kullanıldı.
- evaluation/evaluate.py script'i oluşturuldu.
- Hit@K, Mean Reciprocal Rank (MRR) ve retrieval latency metrikleri kullanıldı.
- Beş farklı chunk size ve overlap kombinasyonu, üç farklı Top-K değeri ve reranking açık/kapalı durumları test edildi.
- Toplam 30 konfigürasyon üzerinden 480 retrieval sorgusu çalıştırıldı.
- Deney sonuçları CSV formatında saklandı.

#### Reranking Candidate Sweep
- İlk retrieval deneyinde en yüksek Hit@K değerini veren konfigürasyon sabit tutuldu.
- Reranking candidate sayısı 5, 10, 15, 20 ve 30 olarak değiştirilerek test edildi.
- Toplam 80 ek retrieval sorgusu çalıştırıldı.
- Candidate hit, final hit, MRR ve latency değerleri karşılaştırıldı.
- Reranking candidate sayısının artırılmasının her zaman retrieval başarısını iyileştirmediği gözlemlendi.

#### End-to-End LLM Evaluation
- evaluation/evaluate_llm.py oluşturuldu.
- Retrieval performansındaki değişimlerin nihai LLM cevap kalitesine etkisi incelendi.
- Üç farklı konfigürasyon değerlendirildi:
    - Baseline: Chunk size 300, overlap 50, Top-K 3, reranking OFF.
    - Optimized: Chunk size 50, overlap 8, Top-K 5, reranking ON.
    - Balanced: Chunk size 100, overlap 17, Top-K 5, reranking OFF.
- 24 sorunun tamamı üç konfigürasyonda çalıştırılarak toplam 72 LLM sorgusu gerçekleştirildi.
- Cevap doğruluğu, cevap dili, kaynak desteği ve işlem süreleri incelendi.
- Ham LLM cevapları ve gönderilen context'ler CSV formatında saklandı.
- Parametrik değerlendirme aşamasının sonunda toplam 632 deneysel sorguya ulaşıldı.

#### Final Configuration
- Deney sonuçlarına göre balanced konfigürasyon varsayılan sistem konfigürasyonu olarak seçildi.
- Reranking özelliği opsiyonel olarak korundu.
- Ana feature geliştirme aşaması tamamlanarak feature freeze kararı alındı.

### Teknik Kararlar ve Gerekçeleri
- OCR için Türkçe ve İngilizce desteği sağlayan, Python üzerinden kullanılabilen EasyOCR tercih edildi.
- Model yükleme maliyetlerini azaltmak ve uygulamanın başlangıç süresini iyileştirmek amacıyla OCR, embedding ve reranking modellerinde lazy initialization yaklaşımı tercih edildi.
- Embedding tabanlı retrieval'ın semantik olarak birbirine yakın teknik bilgileri her zaman doğru sıralayamaması nedeniyle cross-encoder reranking değerlendirildi.
- Reranking'in lokal işlem maliyetini artırması nedeniyle bütün chunk'lar yerine yalnızca retrieval sonucunda belirlenen adaylar üzerinde uygulanmasına karar verildi.
- pgvector gibi harici vector database alternatifleri değerlendirildi. Ancak mevcut veri ölçeği, geliştirme süresi ve ek servis bağımlılıkları göz önünde bulundurularak NumPy tabanlı lokal index yaklaşımı korundu.
- Evaluation için birbirine benzeyen sensör ve mikrodenetleyici datasheet'leri seçildi. Böylece benzer register isimleri ve farklı ürün varyantları arasındaki ayrımın sistem tarafından ne ölçüde yapılabildiğinin incelenmesi amaçlandı.
- Retrieval başarısının yalnızca doğru dokümanın bulunması üzerinden değil, doğru sayfanın hangi sırada bulunduğu üzerinden de değerlendirilmesi amacıyla Hit@K ve MRR metrikleri kullanıldı.
- Retrieval başarısının doğrudan LLM cevap doğruluğunu temsil etmediği gözlemlendi. Bu nedenle ayrı bir end-to-end evaluation aşaması gerçekleştirildi.
- Parametrik performans testleri aynı kişisel bilgisayar üzerinde gerçekleştirilerek donanım kaynaklı değişkenliğin azaltılması amaçlandı.
- Balanced konfigürasyon, test setinde en yüksek cevap doğruluğunu sağlaması ve varsayılan akışta cross-encoder inference gerektirmemesi nedeniyle tercih edildi.
- Reranking açık olduğunda 10 aday kullanılması, retrieval başarısı ve işlem süresi arasındaki trade-off göz önünde bulundurularak seçildi.

### Karşılaşılan Problemler ve Çözümleri
- İkinci geliştirme bilgisayarında Hugging Face üzerinden embedding modeli yüklenirken HTTP 429 Too Many Requests hatası alındı. Model dosyalarının local cache içerisinde bulunmaması nedeniyle offline yükleme denemesi de başarısız oldu. Geliştirmeye OCR modülü üzerinden devam edilerek zaman kaybı azaltıldı. Sonraki çalışmalarda model yükleme başarılı şekilde gerçekleştirildi.
- PyMuPDF dönüş tipleri nedeniyle Pylance tarafından bazı static type checking uyarıları üretildi. Parser kodundaki ilgili veri tipi ve sayfa numarası işlemleri gözden geçirildi.
- EasyOCR'ın CPU üzerinde çalıştırılması nedeniyle ilk model yükleme ve extraction işlemlerinin görece uzun sürdüğü gözlemlendi. Lazy initialization ile modelin gereksiz yere tekrar yüklenmesi önlendi.
- OCR çıktılarında noktalama, karakter tanıma ve metin okuma sırası hataları gözlemlendi. Mevcut prototip kapsamı içerisinde kabul edilebilir bulunan bu hatalar sınırlama olarak kaydedildi.
- İngilizce sorulara zaman zaman Türkçe cevap verilmesi system prompt talimatları daha açık hale getirilerek giderilmeye çalışıldı. Sonraki 72 LLM değerlendirmesinde cevap dili uyuşmazlığı gözlemlenmedi.
- Bazı cevaplarda dosya adı yerine yalnızca sayfa numarası gösterildiği gözlemlendi. Citation gereksinimleri system prompt içerisinde daha açık belirtildi.
- Benzer anlamdaki sorulara zaman zaman farklı veya çelişkili cevaplar üretildiği gözlemlendi.
- Follow-up soruların conversation history LLM'e aktarılmadığı için anlaşılamadığı tespit edildi. Bu özellik mevcut proje kapsamı dışında bırakıldı.
- Küçük chunk size değerlerinin retrieval performansını iyileştirebildiği ancak chunk sınırlarında bağlam kaybına neden olabildiği gözlemlendi.
- Teknik tabloların ve birbirine benzeyen ürün varyantlarının yorumlanması sırasında yanlış cevaplar üretilebildiği tespit edildi. Layout-aware parsing ve daha gelişmiş tablo işleme teknikleri sonraki geliştirme alanları olarak değerlendirildi.

### Sonraki Adımlar
- Otomatik unit ve integration testlerinin tamamlanması.
- Nihai konfigürasyon ile manuel regression testlerinin gerçekleştirilmesi.
- Tespit edilen hataların giderilmesi.
- Test raporu ve proje dokümantasyonunun hazırlanması.


## 23.12.2026 Çarşamba — Yazılım Doğrulama ve Dokümantasyon

### Yapılan Geliştirmeler

#### Automated Testing
- Pytest kullanılarak tests/test_unit.py altında otomatik test suite oluşturuldu.
- Testlerin gerçek runtime verilerinden bağımsız ve tekrarlanabilir olması amacıyla tmp_path ve monkeypatch fixture'ları kullanıldı.
- Binary, JSON ve NumPy dosyalarının kaydetme ve okuma bütünlüğü doğrulandı.
- Delete All Documents fonksiyonu geçici test dizinleri üzerinden doğrulandı.
- Chunking algoritmasının chunk size, overlap, metadata ve boş metin davranışları test edildi.
- Geçersiz chunking parametreleri için parametrik testler oluşturuldu.
- Native PDF, image OCR ve scanned PDF OCR fallback senaryoları test edildi.
- Embedding boyutları ve L2 normalization doğrulandı.
- Retriever sıralaması, similarity score hesaplaması, Top-K ve boş index davranışları test edildi.
- Chunk ve embedding dosyalarının uyuşmaması durumunda exception üretildiği doğrulandı.
- Mock cross-encoder kullanılarak reranking algoritmasının sıralama davranışı test edildi.
- Context construction ve RAG pipeline entegrasyonu mock bileşenler kullanılarak doğrulandı.
- Boş doküman index'i durumunda gereksiz LLM API çağrısı yapılmadığı doğrulandı.
- Toplam 27 otomatik testin tamamı başarıyla geçti.
- Son test çalıştırması 41,46 saniyede tamamlandı.

#### Bug Fixes
- Chunking fonksiyonunda geçersiz chunk size ve overlap değerlerinin sessizce hatalı sonuç üretebildiği tespit edildi.
- Chunking parametreleri için input validation eklendi.
- embed_query() fonksiyonunun model initialize edilmeden çağrılması durumunda hata oluşturabileceği tespit edildi.
- Query embedding sırasında lazy initialization mekanizmasının doğru kullanılması sağlandı.
- Yapılan düzeltme bağımsız bir Python process'i üzerinden doğrulandı.
- RAG pipeline içerisinde index'in iki defa yüklenmesine neden olan tekrarlı kod kaldırıldı.
- Reranking candidate parametresinin hardcoded bir değer tarafından ezilmesine neden olan hata giderildi.
- Pipeline düzeltmeleri mock tabanlı otomatik testlerle doğrulandı.

#### Manual Regression Testing
- Native PDF, PNG ve scanned PDF dosyalarının aynı anda yüklenmesi test edildi.
- Üç farklı doküman formatından çıkarılan bilgilerin tek bir sorguda kullanılabildiği doğrulandı.
- Teknik datasheet'ler üzerinden Türkçe ve İngilizce soru-cevap testleri gerçekleştirildi.
- Reranking açık ve kapalı çalışma modları test edildi.
- Önceden oluşturulmuş embedding index'inin tekrar kullanılabildiği doğrulandı.
- Cevabı dokümanlarda bulunmayan sorular için sistemin bilgi eksikliğini belirttiği gözlemlendi.
- Delete All Documents işlemi sonrasında eski dokümanlardan yeni cevap üretilmediği doğrulandı.
- Eksik soru durumunda modelin kullanıcıdan açıklama istediği gözlemlendi.
- Karmaşık teknik sorgularda cevap kalitesi sınırlamalarının devam ettiği kaydedildi.

#### Documentation and Release Preparation
- Parametrik deney sonuçları, otomatik test çıktıları ve manuel regression sonuçları TESTING.md içerisinde birleştirildi.
- Deneysel bulgular ve nihai konfigürasyon seçiminin gerekçeleri dokümante edildi.
- API key içermeyen .env.example dosyası oluşturuldu.
- Git tarafından takip edilen dosyalar kontrol edildi.
- Runtime data ve environment credential'larının repository tarafından takip edilmediği doğrulandı.
- Test fixture'ları ve evaluation sonuçlarının repository içerisinde bulunduğu doğrulandı.
- Kritik bir hata tespit edilmediği sürece yeni kod değişikliği yapılmaması amacıyla code freeze kararı alındı.

### Teknik Kararlar ve Gerekçeleri
- Yazılım doğrulaması ve model performansı değerlendirmesi birbirinden bağımsız ele alındı.
- Deterministik algoritmik davranışların gerçek model inference gerektirmeden test edilebilmesi amacıyla mock ve monkeypatch kullanıldı.
- Gerçek OCR ve embedding modellerinin çıktı davranışları ayrıca integration testleriyle doğrulandı.
- OCR çıktısında küçük karakter ve noktalama farklılıklarının kabul edilebilmesi amacıyla SequenceMatcher tabanlı metin benzerliği ölçümü kullanıldı.
- OCR fixture'ları için minimum %95 metin benzerliği kabul kriteri belirlendi.
- Gerçek LLM API çağrıları otomatik pipeline testlerinden izole edilerek API kotasına ve ağ bağlantısına bağımlılık azaltıldı.
- Parametrik değerlendirme sırasında kullanılmış olan test veri setinin aynı zamanda konfigürasyon seçiminde de kullanılması nedeniyle sonuçların bağımsız bir test setine doğrudan genellenemeyeceği raporda belirtildi.
- Teslim öncesinde yeni feature geliştirmek yerine mevcut özelliklerin doğrulanması, dokümantasyon ve tekrarlanabilirliğe öncelik verilmesine karar verildi.

### Karşılaşılan Problemler ve Çözümleri
- Chunking input validation eksiklikleri giderildi.
- Query embedding lazy initialization hatası giderildi.
- RAG pipeline içerisindeki gereksiz index yükleme işlemi kaldırıldı.
- Reranking candidate config parametresinin doğru şekilde kullanılması sağlandı.
- Pytest çalıştırmalarında kullanılan üçüncü parti EasyOCR ve PyTorch kütüphanelerinden deprecation ve CPU memory optimization warning'leri alındı. Uyarılar testlerin çalışmasını engellemediğinden mevcut dependency kombinasyonu korundu.
- Manuel regression sırasında bazı karmaşık teknik soruların cevaplanamadığı gözlemlendi. Bu durum sistemin bilinen sınırlamaları arasında kaydedildi.

### Test Sonuçları
- Otomatik testler: 27/27 PASS.
- Toplam test süresi: 41,46 saniye.
- PNG OCR metin benzerliği: %98,20.
- Scanned PDF OCR metin benzerliği: %98,65.
- Toplam parametrik değerlendirme sorgusu: 632.
- Ayrıntılı deney sonuçları, metodoloji ve hata analizi TESTING.md içerisinde bulunmaktadır.

### Sonraki Adımlar
- README.md dosyasının tamamlanması.
- Temiz bir Python environment üzerinden kurulum ve çalıştırma işlemlerinin doğrulanması.
- requirements.txt ve kurulum talimatlarının son kez kontrol edilmesi.
- Uygulamanın temel özelliklerini, teknik kararları, test sonuçlarını ve bilinen sınırlamalarını gösteren 3-5 dakikalık demo videosunun hazırlanması.
- Repository içeriğinin ve credential güvenliğinin son kez kontrol edilmesi.
- GitHub repository'nin public hale getirilmesi ve case study submission işleminin tamamlanması.

### Teslim Öncesi Son Doğrulamalar
- README.md tamamlandı.
- Yeni bir Python environment üzerinde temiz kurulum doğrulandı.
- Otomatik testlerin tamamı başarılı oldu (27/27).
- Demo videosu hazırlanarak README.md içerisine bağlantısı eklendi.
- Repository public hale getirildi.
- Repository ve demo videosunun harici erişilebilirliği doğrulandı.
- Proje teslimata hazır hale getirildi.