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



## 21 - 22.12.2026 Pazartesi Salı Validation ve Prompt Engineering

### Yapılan Geliştirmeler
####System Prompt Refinement
- Dil gereksinimlerinin daha açık şekilde tanımlanması.
- Türkçe ve İngilizce cevap dili için örneklerin eklenmesi.
- Grounding, citation ve response style talimatlarının ayrı bölümlere ayrılması.
- Retrieval parametreleri sabit tutularak prompt değişikliğinin test edilmesi.

####Reranking Ablation Study
- Aynı Türkçe CV üzerinden dört ilişkili Türkçe ve İngilizce soru oluşturulması.
- Baseline retrieval ile cross-encoder reranking sonuçlarının karşılaştırılması.
- Doğru bilginin bulunduğu sayfanın sıralamasının incelenmesi.
- Reranking'in Türkçe sorularda sınırlı bir iyileşme sağladığının gözlemlenmesi.
- İngilizce sorularda sıralama iyileşmesi gözlemlenmemesi.

- Feature freeze kararı alınması.

### Teknik Kararlar ve Gerekçeleri
- ...

### Karşılaşılan Problemler ve Çözümleri
- İngilizce sorulara zaman zaman Türkçe cevap verilmesi.
- Bazı cevaplarda dosya adı yerine yalnızca sayfa numarası gösterilmesi.
- Benzer anlamdaki sorulara çelişkili cevaplar üretilmesi.
- Follow-up soruların conversation history bulunmaması nedeniyle anlaşılamaması.

### Sonraki Adımlar
- ...




## 18.12.2026

### Yapılan Geliştirmeler
- ...

### Teknik Kararlar ve Gerekçeleri
- ...

### Karşılaşılan Problemler ve Çözümleri
- ...

### Sonraki Adımlar
- ...