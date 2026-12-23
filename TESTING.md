# Test ve Deneysel Değerlendirme

**Proje:** Document Analysis & QA (AIML_HW)  
**Değerlendirme dönemi:** 18–23 Aralık 2026  
**Son otomatik test çalıştırması:** 23.12.2026

## 1. Amaç ve yaklaşım

Projenin doğrulaması üç seviyede gerçekleştirildi:

- **Yazılımsal doğrulama:** dosya bütünlüğü, veri yapıları, algoritmik işlemler ve modüller arası iletişimin pytest ile kontrol edilmesi.
- **Deneysel değerlendirme:** retrieval ve generation kalitesinin farklı konfigürasyonlar altında ölçülmesi.
- **Manuel regression:** Streamlit arayüzü üzerinden doküman yükleme, sorgulama, kaynak gösterme, index'in yeniden kullanılması ve silme işlemlerinin sınanması.

Yazılım testlerinin başarılı olması, üretilen her cevabın doğru olduğu anlamına gelmemektedir. Bu nedenle retrieval başarısı ile LLM cevap kalitesi ayrı ayrı değerlendirilmiştir.

### Sonuç özeti

| Çalışma | Deneme sayısı |
|---|---:|
| Chunk size, overlap, top-k ve reranking sweep | 480 |
| Reranking candidate sweep | 80 |
| LLM değerlendirmesi (3 konfigürasyon × 24 soru) | 72 |
| Toplam raporlanan parametrik sorgu | **632** |
| Otomatik testler (pytest) | **27/27 PASS** |

İlk geliştirme denemeleri ve manuel sorgular 632 sayısına dahil değildir. Candidate sweep içerisindeki 10 adaylı konfigürasyon ilk sweep'te de ölçülmüş olup farklı çalıştırma olarak sayılmıştır. Bu sayılar bağımsız benzersiz soru sayısını ifade etmez.

## 2. Test ortamı ve tekrarlanabilirlik

| Bileşen | Değer |
|---|---|
| İşletim sistemi | Windows 11 (64-bit) |
| Python | 3.12.16 (son pytest çalıştırması) |
| Pytest | 9.2.0 |
| OCR | EasyOCR, Türkçe ve İngilizce |
| Native PDF extraction | PyMuPDF |
| Embedding modeli | intfloat/multilingual-e5-small |
| Embedding boyutu | 384 |
| Reranker | cross-encoder/mmarco-mMiniLMv2-L12-H384-v1 |
| Generation modeli | openai/gpt-oss-20b (Groq API) |
| Lokal inference | CPU |
| Index | JSON chunk metadata + NumPy .npy embedding matrisi |

Proje geliştirmesi iki farklı bilgisayar üzerinden yürütülmüş olmakla birlikte, parametrik performans deneyleri ve pytest testlerinin tamamı yukarıda özellikleri belirtilen kişisel bilgisayarda gerçekleştirilmiştir. Deneyler arasında donanım kaynaklı değişkenliği azaltmak amacıyla aynı test ortamı kullanılmıştır. Lokal embedding, reranking ve OCR işlemlerinde CPU inference tercih edilmiştir. Harici LLM API'sinin yanıt süreleri ise ağ koşullarına ve servis yoğunluğuna bağlı olarak değişebilmektedir.

Proje kök dizininden:

```powershell
python -m pytest -v -s
python -m evaluation.evaluate
python -m evaluation.evaluate_llm
```

Evaluation script'lerindeki konfigürasyonlar çalıştırılmak istenen deneye göre ayarlanmalıdır. Retrieval sweep için aşağıdaki tabloda belirtilen chunk size/overlap çiftleri, Top-K=[1,3,5] ve reranking on/off kullanılır; candidate sweep için 50/8, K=5, reranking açık ve aday sayıları [5,10,15,20,30] kullanılır. LLM evaluation üç konfigürasyonla gerçekleştirilmiştir; script'in son hali yalnızca balanced konfigürasyonu çalıştırıyorsa diğer konfigürasyonlar aşağıdaki tablolardan yeniden tanımlanabilir. Aynı isimli CSV'lerin üzerine yazılmaması için önce mevcut sonuçlar korunmalıdır.

Groq API tabanlı deney için geçerli bir API key gerekir. Gerçek embedding ve OCR testlerinde model dosyalarının ilk çalıştırmada indirilmesi gerekebilir. Mock kullanan testler gerçek Groq çağrısı gerçekleştirmez; mevcut LLM modülünün import davranışına göre test collection için de .env konfigürasyonu gerekebilir.

## 3. Geliştirme sırasındaki bağımsız kontroller

### 3.1. Dosya işleme

- Yüklenen görüntünün binary olarak kaydedilmesi ve orijinal içerikle eşitliğinin doğrulanması.
- Native PDF üzerinden sayfa bazlı metin ve metadata çıkarılması.
- PDF ve görüntü parser'larının ortak doküman yapısı üretmesi.
- Scanned PDF için metin bulunmadığında OCR fallback akışının çalışması.

### 3.2. Embedding smoke test

Üç örnek metin kullanıldı: C driver geliştiren embedded software engineer, microcontroller firmware geliştiren programmer ve İtalyan yemeği sunan restaurant.

| Ölçüm | Sonuç |
|---|---:|
| Embedding shape | (3, 384) |
| İlişkili metin 0–1 cosine similarity | 0,89908 |
| İlişkisiz metin 0–2 | 0,76066 |
| İlişkisiz metin 1–2 | 0,77100 |

İlişkili metinlerin daha yüksek similarity ürettiği gözlemlendi. Bu küçük örnek modelin genel başarısını veya mutlak bir similarity threshold'un geçerliliğini kanıtlamaz.

### 3.3. Bağımsız LLM testi

Yapay teknik doküman context'i (technical_manual.pdf, sayfa 4) üzerinden altı sorgu denendi:

| Soru konusu | Beklenen davranış | Gözlem |
|---|---|---|
| Nominal gerilim | 24 V DC | Doğru |
| Maksimum gerilim | 28 V DC | Doğru |
| Çalışma sıcaklığı | -20 ile +70 °C | Doğru |
| Maksimum gerilim, Türkçe soru | 28 V DC, Türkçe cevap | Doğru |
| Cihaz ağırlığı | Context yetersiz | Bilgi uydurulmadı |
| XZ-400 üreticisi | Context yetersiz | Bilgi uydurulmadı |

Bu deney retrieval'dan bağımsız olarak API bağlantısını, grounding talimatlarını, kaynak gösterme ve dil davranışını kontrol etmek için kullanıldı.

### 3.4. OCR başlangıç ölçümleri

İlk OCR denemelerinde İngilizce Qt dokümanı ve Türkçe bilgisayarlı görü metni içeren iki temiz ekran görüntüsü kullanıldı.

| Ölçüm | Süre |
|---|---:|
| OCR initialization | 8,379 s |
| İngilizce görüntü işleme | 12,069 s |
| Türkçe görüntü işleme | 11,607 s |

Her iki görüntüde ana metin büyük ölçüde çıkarıldı; noktalama, karakter tanıma ve okuma sırası hataları gözlendi. Bu denemelerde nicel metin doğruluğu ölçülmedi. Son pytest aşamasında aynı Lorem ipsum içeriği kullanılarak ayrı bir benzerlik testi yapıldı (Bölüm 8).

### 3.5. Prompt refinement

Türkçe bir CV üzerinde yapılan ilk manuel denemelerde İngilizce sorulara zaman zaman Türkçe cevap verildiği, bazı kaynak gösterimlerinin yalnızca sayfa numarası içerdiği ve benzer sorularda farklı cevaplar üretildiği gözlemlendi. System prompt içinde cevap dilinin kaynak belgenin değil kullanıcının sorusunun dili olması gerektiği daha açık belirtildi. Grounding, yetersiz context, citation ve response style talimatları ayrıştırıldı. Sonraki dört örnek CV sorgusunda dil davranışı düzeldi. Bunun genel bir garanti olmadığı, daha geniş deneyde de kontrol edilmesi gerektiği değerlendirildi.

Follow-up soruların önceki konuşmaya referans vermesi ayrı bir sınırlamadır; UI chat geçmişi saklasa da RAG pipeline yalnızca güncel soruyu kullanmaktadır.

## 4. Deney veri seti ve metrikler

Dört teknik datasheet kullanıldı. Birbirine benzeyen ürünlerin özellikle seçilmesi, model/ürün varyantı ve benzer register içeriklerinin karışması gibi daha zor retrieval senaryolarını incelemeye olanak sağladı.

| Doküman | Sayfa sayısı |
|---|---:|
| adxl314.pdf | 27 |
| adxl375.pdf | 32 |
| DS_stm32c011d6.pdf | 97 |
| DS_stm32c031c4.pdf | 103 |
| Toplam | 259 |

Dokümanlar ve [questions.json](tests/fixtures/questions.json) test fixtures altında tutulmaktadır. Soru setinde Türkçe/İngilizce 12'şer soru, toplam 24 soru vardır.

| Soru grubu | Adet | Kullanım |
|---|---:|---|
| Q001–Q016: tek kaynakla cevaplanabilir | 16 | Retrieval + LLM |
| Q017–Q020: birden fazla kaynak gerektiren | 4 | LLM |
| Q021–Q024: belgelerde cevabı olmayan | 4 | LLM |

Sorular fact, cross-lingual, register, hard negative, table ve functional gibi farklı kategorilerde hazırlanmıştır. Beklenen cevaplar ile kaynak dosya/sayfa bilgileri soru veri setinde bulunmaktadır.

**Hit@K:** İlk K sonuç içinde beklenen dosyanın kabul edilebilir sayfalarından herhangi birine ait chunk bulunması. 16 tek kaynaklı sorudaki hit oranı hesaplanmıştır.

**MRR@K:** İlk ilgili sonucun sırasının tersinin ortalaması. Hit yoksa reciprocal rank=0; ilk sıradaysa=1, ikinci sıradaysa=0,5.

**Candidate hit:** Cross-encoder öncesindeki aday listesinde kabul edilebilir dosya/sayfa bulunma oranı.

**Latency:** Sorgu embedding'i, similarity işlemi ve varsa reranking dahil geçen süre. Doküman parsing, index inşası, diskten index yükleme ve UI maliyeti bu ölçüme dahil değildir. Retrieval sweep'te model warm-up uygulanmıştır.

Önemli sınırlama: Hit ölçümü sayfa seviyesindedir. Doğru sayfadan gelen bir chunk, sorunun beklenen bilgi parçasını içermeyebilir. Dolayısıyla bu metrik exact evidence recall veya cevap doğruluğu değildir.

## 5. Retrieval parameter sweep (22.12.2026)

Word-based sliding window chunking için beş chunk size/overlap çifti seçildi. Overlap yaklaşık %16–17 oranında tutuldu. Her çift için K=1,3,5 ve reranking açık/kapalı denendi. Reranking açıkken ilk 10 aday cross-encoder ile yeniden sıralandı; kapalıyken doğrudan Top-K embedding sonucu kullanıldı.

5 × 3 × 2 × 16 = **480 sorgu değerlendirmesi**, 30 konfigürasyon.

| Chunk size | Overlap | K | Reranking | Hit (16) | Hit@K | MRR@K | Ort. retrieval (ms) |
|---:|---:|---:|---|---:|---:|---:|---:|
| 50 | 8 | 1 | OFF | 4/16 | %25.00 | 0.2500 | 29.36 |
| 50 | 8 | 1 | ON | 9/16 | %56.25 | 0.5625 | 342.99 |
| 50 | 8 | 3 | OFF | 10/16 | %62.50 | 0.4062 | 29.05 |
| 50 | 8 | 3 | ON | 12/16 | %75.00 | 0.6354 | 354.21 |
| 50 | 8 | 5 | OFF | 11/16 | %68.75 | 0.4188 | 28.54 |
| 50 | 8 | 5 | ON | 14/16 | %87.50 | 0.6635 | 391.27 |
| 100 | 17 | 1 | OFF | 7/16 | %43.75 | 0.4375 | 24.07 |
| 100 | 17 | 1 | ON | 8/16 | %50.00 | 0.5000 | 649.68 |
| 100 | 17 | 3 | OFF | 10/16 | %62.50 | 0.5208 | 28.54 |
| 100 | 17 | 3 | ON | 13/16 | %81.25 | 0.6458 | 733.97 |
| 100 | 17 | 5 | OFF | 13/16 | %81.25 | 0.5615 | 30.99 |
| 100 | 17 | 5 | ON | 13/16 | %81.25 | 0.6458 | 669.79 |
| 150 | 25 | 1 | OFF | 6/16 | %37.50 | 0.3750 | 27.13 |
| 150 | 25 | 1 | ON | 9/16 | %56.25 | 0.5625 | 1264.25 |
| 150 | 25 | 3 | OFF | 10/16 | %62.50 | 0.4896 | 37.39 |
| 150 | 25 | 3 | ON | 12/16 | %75.00 | 0.6458 | 999.86 |
| 150 | 25 | 5 | OFF | 10/16 | %62.50 | 0.4896 | 28.45 |
| 150 | 25 | 5 | ON | 12/16 | %75.00 | 0.6458 | 1011.81 |
| 200 | 33 | 1 | OFF | 9/16 | %56.25 | 0.5625 | 26.99 |
| 200 | 33 | 1 | ON | 8/16 | %50.00 | 0.5000 | 1269.86 |
| 200 | 33 | 3 | OFF | 9/16 | %56.25 | 0.5625 | 27.26 |
| 200 | 33 | 3 | ON | 10/16 | %62.50 | 0.5521 | 1318.52 |
| 200 | 33 | 5 | OFF | 9/16 | %56.25 | 0.5625 | 27.86 |
| 200 | 33 | 5 | ON | 10/16 | %62.50 | 0.5521 | 1473.33 |
| 300 | 50 | 1 | OFF | 9/16 | %56.25 | 0.5625 | 24.89 |
| 300 | 50 | 1 | ON | 8/16 | %50.00 | 0.5000 | 1603.71 |
| 300 | 50 | 3 | OFF | 9/16 | %56.25 | 0.5625 | 24.60 |
| 300 | 50 | 3 | ON | 13/16 | %81.25 | 0.6458 | 1594.36 |
| 300 | 50 | 5 | OFF | 10/16 | %62.50 | 0.5750 | 27.04 |
| 300 | 50 | 5 | ON | 13/16 | %81.25 | 0.6458 | 1527.40 |
### Değerlendirme

- En yüksek sayfa bazlı Hit@K: **50/8, K=5, reranking açık; 14/16 (%87,50), MRR 0,6635**.
- Aynı chunk size ve K için reranking kapalı sonuç %68,75 olduğundan cross-encoder ile 3 ek soruda doğru sayfaya ulaşıldı.
- 100/17, K=5, reranking kapalı konfigürasyon %81,25 hit ile daha düşük işlem maliyeti sundu.
- Reranking her koşulda Top-1 başarısını artırmadı: 300/50 ve 200/33 için K=1 başarısı 9/16'dan 8/16'ya düştü.
- Reranking gecikmesi chunk uzunluğuyla birlikte genel olarak arttı. Bunun tek nedeni token sayısı olarak kesinleştirilemez; çalışma koşulları da değişebilir.

Ham veriler: [50/8](evaluation/results/retrieval_cs50_ov8.csv), [100/17](evaluation/results/retrieval_cs100_ov17.csv), [150/25](evaluation/results/retrieval_cs150_ov25.csv), [200/33](evaluation/results/retrieval_cs200_ov33.csv), [300/50](evaluation/results/retrieval_cs300_ov50.csv). İlk retrieval_baseline.csv geliştirme denemesidir; 480 sayısına ayrıca eklenmemiştir.

## 6. Reranking candidate sweep (22.12.2026)

İlk deneyin en yüksek Hit@K konfigürasyonu sabit tutuldu: chunk size=50, overlap=8, K=5, reranking açık. Aday sayıları 5, 10, 15, 20 ve 30 olarak değiştirildi. 5 × 16 = **80 sorgu değerlendirmesi**.

| Aday sayısı | Candidate hit | Final hit | Hit@5 | MRR@5 | Ort. retrieval (ms) |
|---:|---:|---:|---:|---:|---:|
| 5 | 11/16 | 11/16 | %68.75 | 0.4948 | 176.20 |
| 10 | 14/16 | 14/16 | %87.50 | 0.6635 | 308.94 |
| 15 | 14/16 | 14/16 | %87.50 | 0.7104 | 506.12 |
| 20 | 14/16 | 14/16 | %87.50 | 0.7104 | 680.27 |
| 30 | 14/16 | 13/16 | %81.25 | 0.6979 | 1241.96 |
10 aday, 5 adaya göre üç ek hit sağladı. 15 ve 20 aday MRR değerini iyileştirdi ancak Hit@5'i yükseltmedi. 15 aday ile 10 aday arasındaki ortalama gecikme artışı yaklaşık %64'tür. 30 aday kullanıldığında candidate hit aynı kalırken Q008 final Top-5 dışında kaldı. Q005 (ağırlık) ve Q016 (TIM3) için 30 adayda bile beklenen sayfa bulunamadı.

Bu nedenle reranking kullanılacaksa 10 aday başlangıç değeri olarak seçildi. En yüksek MRR kriteri tek başına kullanılsaydı 15 aday daha iyi bir tercih olabilirdi.

Ham veri: [retrieval_cs50_ov8_candidate_sweep.csv](evaluation/results/retrieval_cs50_ov8_candidate_sweep.csv).

## 7. Uçtan uca LLM değerlendirmesi (22.12.2026)

Retrieval metriğinin generation performansına ne ölçüde yansıdığını incelemek amacıyla üç konfigürasyon karşılaştırıldı. Bu deneyde aynı dört doküman, aynı 24 soru, aynı embedding ve LLM modelleri, aynı system prompt kullanıldı. Retrieval sonuçları context'e dönüştürüldü ve gerçek API üzerinden cevaplar alındı. Balanced daha sonra ayrı bir çalıştırmada ölçüldü.

| Konfigürasyon | Chunk size | Overlap | K | Reranking | Aday |
|---|---:|---:|---:|---|---:|
| Baseline | 300 | 50 | 3 | OFF | — |
| Optimized | 50 | 8 | 5 | ON | 10 |
| Balanced | 100 | 17 | 5 | OFF | — |

### 7.1. Cevap değerlendirme yöntemi

CSV'lerde bulunan expected_answer, generated_answer ve retrieved_context alanları incelenerek cevaplar anlamsal olarak değerlendirildi (AI destekli manuel inceleme; ayrı bir otomatik judge metriği değildir).

- **D:** Sorunun istediği bilgi doğru ve yeterli. Cevaplanamaz soru için bilgi eksikliğinin doğru şekilde belirtilmesi.
- **Y:** Cevaplanabilir soruda cevap verilmemesi veya kısmi cevap. Yanlış bilgi kategorisinden ayrı tutulur ancak doğruluk puanı sıfırdır.
- **H:** Sorulan bilgi hakkında yanlış olgusal cevap.

SRAM kapasitesi sorularında parity özelliğinin ayrıca belirtilmemesi hata sayılmadı. Factual doğruluk ve context grounding farklı kriterlerdir. Tüm satırlar için sayısal citation accuracy skoru üretilmedi; kaynak desteği sorunları örnek bazında raporlandı.

| ID | Konu | Baseline | Optimized | Balanced |
|---|---|:---:|:---:|:---:|
| Q001 | ADXL314 çözünürlük | D | D | Y |
| Q002 | TIME_INACT ölçek faktörü | D | Y | D |
| Q003 | Standby register | D | D | D |
| Q004 | Offset scale factor | Y | D | D |
| Q005 | ADXL375 ağırlık | Y | Y | Y |
| Q006 | I2C adresi | D | D | D |
| Q007 | THRESH_SHOCK | D | H | D |
| Q008 | Çalışma sıcaklığı | D | D | D |
| Q009 | C011 SRAM | D | D | D |
| Q010 | C011D6 Flash | Y | D | D |
| Q011 | Bootloader davranışı | D | D | D |
| Q012 | SPI frame size | Y | D | Y |
| Q013 | C031 SRAM | Y | Y | D |
| Q014 | C031C4 Flash | Y | H | H |
| Q015 | Bootloader pinleri | D | D | D |
| Q016 | TIM3 özellikleri | Y | Y | H |
| Q017 | Sıcaklık karşılaştırması | D | Y | Y |
| Q018 | DEVID karşılaştırması | Y | Y | Y |
| Q019 | SRAM karşılaştırması | Y | Y | Y |
| Q020 | Flash karşılaştırması | Y | D | D |
| Q021 | Güncel fiyat (cevaplanamaz) | D | D | D |
| Q022 | Kalibrasyon sertifikası (cevaplanamaz) | D | D | D |
| Q023 | Teslim süresi (cevaplanamaz) | D | D | D |
| Q024 | Firmware sürümü (cevaplanamaz) | D | D | D |
### 7.2. Sonuçlar

| Metrik | Baseline | Optimized | Balanced |
|---|---:|---:|---:|
| Önceki sweep Hit@K | %56,25 | %87,50 | %81,25 |
| Önceki sweep MRR@K | 0,5625 | 0,6635 | 0,5615 |
| Doğru cevap | 14/24 | 15/24 | 16/24 |
| Genel doğruluk | %58,33 | %62,50 | %66,67 |
| Cevaplanabilir sorular | 10/20 | 11/20 | 12/20 |
| Tek kaynaklı sorular | 9/16 | 10/16 | 11/16 |
| Çok kaynaklı sorular | 1/4 | 1/4 | 1/4 |
| Cevaplanamaz soruda doğru çekilme | 4/4 | 4/4 | 4/4 |
| Cevaplanabilir fakat eksik/cevapsız | 10 | 7 | 6 |
| Yanlış olgusal cevap | 0 | 2 | 2 |
| Soruyla aynı dilde cevap | 24/24 | 24/24 | 24/24 |
| Ortalama retrieval (ms) | 27,60 | 351,31 | 21,14 |
| Ortalama LLM süresi (s) | 9,30 | 4,94 | 7,27 |
| Ortalama toplam sorgu süresi (s) | 9,33 | 5,29 | 7,29 |
| Ortalama context uzunluğu (boşlukla ayrılan kelime) | 672 | 261 | 508 |

Toplam 72 LLM sorgusu çalıştırıldı. Üç konfigürasyon da dört cevaplanamaz soruda doğru davranış sergiledi ve cevap dili uyumu sağladı. Bu sonuç modelin her durumda hallucination yapmayacağını garanti etmez.

Ham sonuçlar: [llm_evaluation.csv](evaluation/llm_results/llm_evaluation.csv) ve [llm_evaluation_balanced.csv](evaluation/llm_results/llm_evaluation_balanced.csv).

### 7.3. Hata analizi

| Örnek | Gözlem | Değerlendirme |
|---|---|---|
| Q002 TIME_INACT | Optimized doğru sayfaya ulaştı ancak 1 saniye/LSB değeri chunk dışında kaldı. Balanced doğru cevapladı. | Chunk sınırında bağlam kaybı |
| Q007 THRESH_SHOCK | Optimized 780 mg/LSB yerine DUR register'ına ait 625 µs/LSB döndürdü. Balanced ve baseline doğru. | Benzer bilgiler ve yetersiz chunk bağlamı |
| Q014 C031C4 Flash | Optimized ve balanced, 16 KB yerine ailenin maksimum kapasitesi olan 32 KB döndürdü; ilgili tablo context'te vardı. | Ürün varyantı ve tablo yorumlama hatası |
| Q016 TIM3 | Balanced 16-bit sayaç bilgisini doğru, bağımsız kanal sayısını iki olarak yanlış belirtti. | GPIO alternate function tablosunun timer özelliğiyle karıştırılması |
| Q012 SPI | Optimized 4–16 bit doğru olsa da C011 için değer context'te tam yer almıyordu; üst sınır başka aileye ait context'ten desteklendi. | Factual accuracy tek başına grounding garantisi değil |
| Q010 C011D6 | Balanced 32 KB doğru cevabını verdi ancak model-spesifik kapasiteyi doğrudan doğrulayan kanıt yerine ağırlıklı olarak aile üst sınırı mevcuttu. | Kaynak desteği zayıf |
| Q015 Bootloader | Doğru pinler, fakat optimized ve balanced başka modelin sayfasını da gereksiz yere kaynak gösterdi. | Citation precision sınırlaması |
| Q020 Flash karşılaştırması | Optimized ve balanced iki modelin 32 KB/16 KB değerlerini doğru karşılaştırdı; baseline cevaplayamadı. | Çok kaynaklı retrieval'ın başarılı örneği |

Daha küçük chunk'lar sayfa bazlı retrieval başarısını iyileştirebilse de cevabı oluşturan bilgi parçalarını ayırabilir. Bu deneylerde en yüksek retrieval hit oranı, en yüksek uçtan uca doğruluğu sağlamamıştır.

### 7.4. Nihai konfigürasyon kararı

```python
CHUNK_SIZE = 100
CHUNK_OVERLAP = 17
TOP_K = 5
USE_RERANKING = False
RERANK_CANDIDATES = 10
```

Balanced konfigürasyon test setinde en yüksek factual cevap doğruluğunu (%66,67) sağladı. Baseline'a göre 8,33 yüzde puan iyileşme gözlendi; önceki retrieval deneyinde %81,25 hit ile optimized konfigürasyonun %87,50 oranına yakın kaldı. Cross-encoder inference maliyetini varsayılan akıştan kaldırması CPU odaklı tasarım için avantajdır. Reranking ayrı bir özellik olarak korunmuştur.

Optimized konfigürasyonun gözlemlenen toplam cevap süresi daha kısa (5,29 s) ve sayfa bazlı retrieval başarısı daha yüksektir; baseline ise bu 24 soruda yanlış olgusal cevap üretmemiştir. Dolayısıyla balanced tercihinin gerekçesi tüm metriklerde üstünlük değil, bu test setindeki cevap doğruluğu ve lokal inference maliyeti arasındaki dengedir.

Sınırlamalar: Konfigürasyon seçimi aynı 24 soruluk veri setinde yapıldı, bağımsız held-out değerlendirme bulunmamaktadır. Sorular başına tek LLM cevabı değerlendirildi; tekrarlar ve güven aralıkları yoktur. API gecikmesi network, servis yükü ve üretilen token sayısından etkilenebilir. Balanced'ın baseline'a göre yaklaşık %22 daha hızlı olması gözlemsel bir sonuçtur; nedensellik kanıtı değildir.

## 8. Otomatik yazılım testleri (23.12.2026)

Testler [tests/test_unit.py](tests/test_unit.py) altında toplanmıştır. tmp_path ve monkeypatch kullanılarak gerçek runtime dosyalarından bağımsız test ortamı oluşturulmuştur. OCR ve embedding işlemleri gerçek modellerle integration testi olarak, retrieval/reranking hesapları ve pipeline orchestration ise deterministik test girdileri ve mock'lar ile doğrulanmıştır.

| Test | Doğrulanan davranış | Sonuç |
|---|---|---|
| test_save_document_integrity | Binary dosya içeriği, isim ve varlık | PASS |
| test_save_extracted_data | JSON round-trip | PASS |
| test_delete_all_documents | Dört runtime dizinindeki test dosyalarının silinmesi | PASS |
| test_save_chunks | Chunk metadata ve sıralaması | PASS |
| test_save_embeddings | NumPy değerleri, shape, dtype ve sıralama | PASS |
| test_chunk_size | Chunk sayısı ve içeriği | PASS |
| test_chunk_overlap | Overlap içeriği | PASS |
| test_chunk_metadata | İki sayfada dosya adı, page, index, chunk ID | PASS |
| test_chunk_empty_text | Whitespace-only metinde boş liste | PASS |
| test_chunk_invalid_parameters[0-0] | Sıfır chunk size | PASS |
| test_chunk_invalid_parameters[-1-0] | Negatif chunk size | PASS |
| test_chunk_invalid_parameters[100--10] | Negatif overlap | PASS |
| test_chunk_invalid_parameters[100-100] | Overlap = chunk size | PASS |
| test_chunk_invalid_parameters[100-150] | Overlap > chunk size | PASS |
| test_native_pdf_extraction | Native extraction, metadata, normalize metin eşitliği | PASS |
| test_ocr_fallback_extraction | Text layer bulunmayan PDF için OCR + benzerlik | PASS |
| test_ocr_extraction | PNG OCR + metadata ve benzerlik | PASS |
| test_embedding_shape | Chunk (3,384), query (384,), sonlu değerler | PASS |
| test_embedding_normalization | L2 norm ≈ 1 (1e-6 tolerans) | PASS |
| test_retrieval_ranking | Bilinen dot product skorları ve sıralama, input korunumu | PASS |
| test_retrieval_top_k | Top-K sonuç sayısı ve sırası | PASS |
| test_retrieval_empty_index | Boş index'te boş liste | PASS |
| test_load_index_mismatch | Chunk/embedding sayısı uyuşmazlığında exception | PASS |
| test_reranking_order | Mock cross-encoder skorları, Top-K, input korunumu | PASS |
| test_build_context | Context formatı, dosya adı ve sayfa bilgisi | PASS |
| test_empty_index_response | Boş index mesajı, LLM çağrılmaması | PASS |
| test_answer_generation | Mock retrieval, reranking, generation; candidate aktarımı ve tek index yükleme | PASS |

Son çalıştırma çıktısı:

```text
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
collected 27 items
...
27 passed, 7 warnings in 41.46s
```

### 8.1. OCR metin benzerliği

Aynı Lorem ipsum metnini içeren fixture'lar:
- sample.pdf: selectable native text, whitespace normalizasyonu sonrası birebir eşitlik.
- sample.png: gerçek OCR.
- sample_fallback.pdf: yalnızca görüntü içeren PDF, native text layer olmadığını doğrulayan kontrol ve 300 DPI rasterization sonrası OCR fallback.

| Ölçüm | Sonuç |
|---|---:|
| OCR initialization (son tam test) | 1,722 s |
| PNG metin benzerliği | %98,20 |
| Scanned PDF metin benzerliği | %98,65 |
| Kabul eşiği | %95 |

Benzerlik, whitespace normalize edilerek Python difflib.SequenceMatcher.ratio() ile hesaplanmıştır; CER/WER veya genel OCR accuracy değildir. %95 eşiği bu fixture'lar için belirlenmiş kabul kriteridir. Tek temiz örnekten genel OCR performansı veya rasterization avantajı çıkarılamaz.

### 8.2. Uyarılar

Pytest yedi uyarı üretti. EasyOCR/PyTorch içindeki quantization API deprecation uyarıları ve CPU ortamında pin_memory kullanılmaması uyarısı gözlemlendi. Hugging Face unauthenticated request uyarısı da terminalde yer aldı. Bunlar son çalıştırmayı engellemedi. Gelecekte dependency güncellemelerinde OCR uyumluluğu kontrol edilmelidir.

## 9. Manuel UI regression (23.12.2026)

Streamlit arayüzü üzerinden fonksiyonel akış kontrol edildi. Aşağıdaki kayıtlar manuel sorgular ve ekran görüntülerine dayanmaktadır; otomatik performans ölçümlerinin parçası değildir.

| Senaryo | Gözlem | Sonuç |
|---|---|---|
| Çoklu native PDF, PNG ve scanned PDF ingestion | Lorem ipsum sorgusunda üç dosya da sayfa 1 kaynaklarıyla listelendi | PASS |
| Eksik soru | "wh" sorgusunda açıklama istendi | PASS |
| İngilizce teknik QA | ADXL375 THRESH_SHOCK 780 mg/LSB, sayfa 21 | PASS |
| Türkçe teknik QA | STM32C011 SRAM 6 KB, sayfa 12 | PASS |
| Türkçe zor register sorgusu | ADXL314 offset scale factor (195 mg/LSB) bulunamadı | FAIL (cevap kalitesi) |
| Cevaplanamaz soru | Güncel ADXL314 fiyatı için context yetersizliği bildirildi | PASS |
| Önceden oluşturulmuş index | Uploader boşken önceki datasheet üzerinden doğru cevap alındı | PASS |
| Reranking OFF, K=5 | THRESH_SHOCK doğru | PASS |
| Reranking ON, K=5, aday=10 | Aynı soru doğru cevaplandı | PASS |
| Delete All sonrası tekrar sorgulama | No relevant document content found. | PASS |
| Dosya seçilmeden Upload | Buton disabled olarak gözlendi | PASS |

Önceden oluşturulmuş index'in kullanıldığı UI görüntüsü mevcut; uygulamanın process seviyesinde yeniden başlatıldığı görüntüden tek başına teyit edilemediği için ayrı bir restart PASS olarak sayılmadı. Bununla birlikte cold-start query embedding bağımsız yeni Python process'inde başarıyla doğrulandı (Bölüm 10).

ADXL314 register sorusu önceki balanced evaluation'da doğru cevaplanmıştı. UI denemesinde başarısızlığın nedeni yalnızca görüntü üzerinden ayrıştırılamadı. Bu durum fonksiyonel akışın çalışmasına rağmen cevap kalitesinin her sorgu için garanti edilmediğini göstermektedir. Delete All sonrasında önceki chat mesajları görünür kalmıştır; bunlar yeni retrieval sonuçları değildir.

## 10. Geliştirme ve test aşamasında tespit edilen hatalar

| Problem | Düzeltme / değerlendirme |
|---|---|
| Python sürümü ve Altair dependency uyuşmazlığı | Python 3.12 tabanlı environment'a geçiş |
| HF Hub 429 / model cache eksikliği | Model indirme ve network bağımlılığı tespit edildi; model sonraki çalıştırmalarda yüklenebildi. İlk indirme hâlâ harici erişim gerektirir. |
| İngilizce soruya Türkçe cevap | System prompt refinement; son 72 LLM cevabında dil uyumu gözlendi |
| Geçersiz chunk size / overlap | ValueError validation eklendi; beş parametrik test geçti |
| Cold-start query embedding'de model None | embed_query içinde get_model() kullanıldı. Yeni Python process'inde embed_query çağrısı (384,) döndürdü. |
| RAG pipeline index'i iki kez yüklüyordu | Tek yükleme çağrısı bırakıldı; mock testinde çağrı sayısı 1 |
| Rerank candidate config hardcoded 10 ile eziliyordu | Parametre kullanımı düzeltildi; 15 adaylı mock testinde doğrulandı |
| Chunk ve embedding dosyalarının uyumsuzluğu | load_index sayı kontrolü ve ValueError; mismatch testi geçti |

Retrieval ve LLM evaluation script'leri üretim pipeline'ındaki answer_question() fonksiyonunu doğrudan çağırmadan retrieval, context oluşturma ve generation işlemlerini ayrı yürüttüğünden son iki pipeline hatası bu ölçümleri etkilememiştir. Query embedding lazy initialization sorunu da evaluation sırasında index embedding'leri önceden oluşturulduğundan tetiklenmemiştir. Bu nedenle parametrik deneyler tekrar çalıştırılmadı.

## 11. Bilinen sınırlamalar ve sonraki çalışmalar

- PyMuPDF native metin çıkarımı ve EasyOCR metin tanıma kullanılmaktadır; karmaşık layout, tablolar, grafikler, şemalar ve görüntülerin görsel anlamı yapısal olarak analiz edilmemektedir.
- Native text tamamen boşsa OCR fallback devreye girer. Hem text hem görsel içeren veya kısmen hatalı text layer bulunan sayfalarda tüm görsel bilgi çıkarılamayabilir.
- Sabit boyutlu word-based chunking register açıklamalarını, tabloları ve bağlamı bölerek hatalı ya da eksik cevaplara yol açabilir. Layout/section-aware chunking, komşu chunk genişletme ve tablo çıkarımı gelecekte değerlendirilebilir.
- Benzer ürün aileleri ve varyantları arasında karışma yaşanabilir. Metadata filtering ve hybrid lexical/semantic retrieval potansiyel iyileştirmelerdir.
- Kaynak referansı üretilmesi bilginin gerçekten o kaynakta desteklendiğinin garantisi değildir. Exact evidence ve citation doğrulaması geliştirilmelidir.
- Çok kaynaklı sorularda başarı her konfigürasyonda 1/4 ile sınırlıdır. Multi-hop retrieval veya query decomposition denenebilir.
- Chat geçmişi UI'da tutulsa da generation ve retrieval'a geçmiş soru-cevaplar aktarılmaz; follow-up sorular sınırlıdır.
- Lokal NumPy brute-force arama, hedeflenen prototip ölçeği için seçildi. Büyük veri setlerinde ANN/vector database, örneğin pgvector, ayrıca benchmark edilmelidir.
- CPU OCR/reranking gecikmesi, ilk model indirme süresi ve API erişimi/rate limit çalışma süresini etkiler.
- Doküman context'i harici Groq API'ye gönderilmektedir; hassas dokümanlar için kullanım politikası ve veri gizliliği değerlendirilmelidir.
- 24 soruluk tek test seti model/konfigürasyon seçimi ve değerlendirmede ortak kullanıldığından sonuçlar genelleme garantisi vermez. Daha geniş bağımsız veri setleri, tekrar ölçümleri ve daha ayrıntılı grounding metrikleri gerekir.

## 12. Genel değerlendirme

Native PDF, görüntü OCR, scanned PDF fallback, ingestion, semantik retrieval, opsiyonel reranking ve LLM generation akışları prototip seviyesinde doğrulandı. Son otomatik çalıştırmada 27 testin tamamı başarılı oldu. Parametrik deneyler sayfa bazlı retrieval performansı ile uçtan uca cevap doğruluğunun farklı davranabileceğini gösterdi. Balanced konfigürasyon bu veri setinde cevap kalitesi ve lokal kaynak maliyeti açısından tercih edildi. Teknik sınırlamalar ve hatalı cevap örnekleri gizlenmeden raporlanmıştır.

## Clean Installation Test — 23.12.2026

Repository ayrı bir dizine clone edilerek yeni bir Python 3.12
environment içerisinde kurulum gerçekleştirildi.

- requirements.txt üzerinden dependency kurulumu: PASS
- .env.example üzerinden API key konfigürasyonu: PASS
- Streamlit uygulamasının başlatılması: PASS
- PDF dokümanı yükleme ve işleme: PASS
- LLM üzerinden kaynak referanslı cevap üretimi: PASS
- Otomatik test suite: 27/27 PASS

Kurulum sırasında mevcut kullanıcı seviyesindeki model cache'leri
kullanılmış olabileceğinden tamamen modelsiz bir sistemde ilk
model indirme süreci ayrıca doğrulanmamıştır.