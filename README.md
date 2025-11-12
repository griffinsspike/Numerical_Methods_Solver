# Sayısal Yöntemler Çalışma Platformu

Bu proje, kök bulma yöntemlerini öğrenmek ve pratik yapmak isteyen öğrenciler için hazırlanan interaktif bir çalışma alanıdır. Hem terminal tabanlı menü hem de basit bir grafik arayüz üzerinden üç farklı mod sunar:

1. **Denklem çözdürme (Özel çözüm)**
2. **Sınava hazırlık soruları**
3. **Konu anlatımı ve adım adım örnekler**

> Buraya arayüz ekran görüntüsü ekleyebilirsiniz.

---

## Kurulum

1. Proje klasörünü bilgisayarınıza kopyalayın veya indirin.
2. Python 3.10+ kurulu olduğundan emin olun.
3. Gerekli paketleri yüklemek için terminalde proje klasöründe şu komutu çalıştırın:

```bash
pip install -r requirements.txt
```

> Grafik arayüzde türev hesaplayabilmek için `sympy` kütüphanesi gerekir. `requirements.txt` bu paketi içerir.

---

## Çalıştırma

### 1. Terminal menüsü

```bash
python main.py
```

- `1` → Denklem çözdürme (kendi fonksiyonunuzla çalışın)
- `2` → Sınava hazırlık soruları (hazır senaryolar)
- `3` → Konu anlatımı ve yönlendirmeli çalışma
- `0` → Çıkış

### 2. Basit grafik arayüz

```bash
python simple_gui.py
```

> Grafik arayüz ekran görüntüsü için buraya alan bırakabilirsiniz.

---

## Modlar ve Parametreler

### 1. Denklem Çözdürme
Öğrencinin kendi fonksiyonunu girerek Bisection, Regula-Falsi, Secant veya Newton-Raphson yöntemleriyle çözüm almasını sağlar.

- **f(x)**: Fonksiyon ifadesi. `x` değişkeni kullanılmalı.
- **f'(x)**: Newton-Raphson için türev ifadesi. Boş bırakırsanız GUI’de “Türevi Hesapla” butonuna basabilirsiniz (Sympy gerekli).
- **Yöntem**: `1` Bisection, `2` Regula-Falsi, `3` Secant, `4` Newton-Raphson.
- **Parametreler**:
  - `a`, `b`: Kapalı aralık uçları (Bisection, Regula-Falsi)
  - `x0`, `x1`: Başlangıç tahminleri (Secant, Newton)
- **Tolerans**: Örn. `0.001` veya `3 x 10 üzeri -4` → terminalde `0.001` veya `3 x 10 üzeri -4`, kod içinde `0.001` ya da `3 * 10**(-4)`.
- **Maks iterasyon**: `0` girilirse otomatik üst sınır kullanılır (7 adım).
- **Gerçek kök**: Biliniyorsa girin; hata hesapları için kullanılır.

> Fonksiyon örneği: `x**3 - 5*x + 1`  
> Tolerans örneği: `0.001` veya `1 * 10**(-4)`  
> Başlangıç değerleri: `a = 0`, `b = 1.5` gibi

### 2. Sınava Hazırlık Soruları
Hazır bir soru bankasından seçilen fonksiyonları verilen başlangıç değerleriyle çözer. Her soru için:

- Önerilen aralık veya başlangıç tahminleri
- Önerilen tolerans ve iterasyon sınırı
- Notlar (örneğin fonksiyonun davranışı)

Kullanıcı isterse tolerans/iterasyon değerlerini değiştirebilir. Sonuçlar tablo olarak gösterilir.

### 3. Konu Çalışma Modu
Her yöntem için:

- Adım adım kuramsal açıklamalar
- Önerilen aralık ve başlangıç değerleriyle yönlendirmeli mini egzersiz
- Otomatik örnek çözümü tablosu

Bu mod, öğrencinin önce teoriyi okumasını, ardından adım adım uygulama yapmasını hedefler.

---

## Sayı Formatı ve Giriş Kuralları

- **Üs alma**: `10^2` yerine `10**2` yazın.
- **Çarpma**: `2x` yerine `2*x` kullanın.
- **Doğal logaritma**: `ln(x)` yerine `log(x)`.
- **Euler sabiti**: `e`.
- **Trigonometrik fonksiyonlar**: `sin(x)`, `cos(x)`, `tan(x)`.
- **Ondalık**: `0.001` gibi noktalı yazın (`virgül` girdileri otomatik olarak noktaya çevrilir).
- **4 ondalık kuralı**: Çalışma modunda kullanıcıdan 4 ondalıklı değer istenir (ör. `1.7320`).

Desteklenen bazı fonksiyonlar: `sin`, `cos`, `tan`, `exp`, `log`, `log10`, `sqrt`, `sinh`, `cosh`, `tanh`, `fabs`, `floor`, `ceil`.

---

## Kod Nasıl Çalışır?

- `main.py` ana menüyü yönlendirir ve ilgili modları çağırır.
- `simple_gui.py` tkinter tabanlı arayüz sağlar.
- `function_repository.py` örnek fonksiyonları ve ifade-çağrı arayüzünü içerir.
- `root_methods.py` tüm kök bulma algoritmalarını (Bisection, Regula-Falsi, Secant, Newton-Raphson) ve hata hesap fonksiyonlarını barındırır.
- `custom_solver.py`, `exam_prep.py`, `study_mode.py`: Menü seçeneklerinin mantığını içerir.
- `prompt_utils.py`: Kullanıcıdan veri alma yardımcıları (sayısal kontrol vb.).

Modüller arası paylaşım sadece gerekli fonksiyonlar seviyesinde tutulmuştur, böylece her mod kendi başına test edilebilir.

---

## Önerilen Çalışma Akışı

1. `python simple_gui.py` ile grafik arayüzde modları keşfedin.
2. `Denklem Çöz` sekmesinde kendi fonksiyonlarınızla deneyin.
3. `Sınav Pratiği` sekmesinde rastgele sorularla hız kazanabilirsiniz.
4. `Konu Çalış` sekmesinde teoriyi pekiştirin.
5. Terminal menüsünü (`python main.py`) açarak komut satırı pratiği de yapabilirsiniz.


Başarılar! 🎓

