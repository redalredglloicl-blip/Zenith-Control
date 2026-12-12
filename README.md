# Zenith-Control

تحكم لينا بالآيفون عن بُعد عبر Tailscale + pairing + agent-iphone.

> مستودع خاص. لا ترفع ملف pairing أو أي رمز إلى GitHub أبدًا. لا يوجد كود signer app هنا.

## الربط والاقتران

1. ثبّت Tailscale على الآيفون وعلى جهاز لينا، وسجّل الدخول بالحساب نفسه، وفعّل الاتصال في الجهازين.
2. تأكد أن الجهازين ظاهران في Tailscale، ودوّن اسم الآيفون وعنوانه (يبدأ عادة بـ `100.`).
3. شغّل `agent-iphone` على جهاز لينا وابدأ إنشاء pairing منه، واحفظ ملف pairing محليًا فقط.
4. ضع ملف pairing في مجلد a-Shell على الآيفون عبر تطبيق Files، ثم شغّل سكربت التصدير:

   ```sh
   sh export-pairing.sh
   ```

   أو حدّد المسار صراحة:

   ```sh
   sh export-pairing.sh ~/Documents/pairing.json
   ```

5. انقل الناتج من `~/Documents/Zenith-Control-export/` إلى لينا عبر Tailscale فقط، وأكمل استيراد pairing في `agent-iphone`، ووافق على أي طلب تأكيد يظهر على الآيفونring وأزل الجهاز م
تحكم عن بُعد بالآيفون بواسطة لينا عبر Tailscale + pairing + agent-iphone
