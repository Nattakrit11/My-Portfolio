package gui;

import javafx.scene.image.Image;

public class GameConfig {
    // ไอคอนตัวละครเริ่มต้น (เดี๋ยวจะถูกเปลี่ยนตอนผู้เล่นกดเลือกในหน้า Character Select)
    public static Image playerIcon = new Image(ClassLoader.getSystemResource("picture/lose.png").toString());

    // ล็อกรูปพื้นหลัง 3 ส่วน (ดึงจากไฟล์ .jpg ที่คุณอัปโหลดมา)
    // 1. HealthPointPane ใช้รูปธีมถนน (Street Theme)
    public static Image healthBg = new Image(ClassLoader.getSystemResource("picture/pjsk_bg/bg_unite03.png").toString());

    // 2. CardField ใช้รูปธีมเวทีคอนเสิร์ต (Stage Theme)
    public static Image cardFieldBg = new Image(ClassLoader.getSystemResource("picture/pjsk_bg/bg_unite02.png").toString());

    // 3. PlayerHandPane ใช้รูปธีมนามธรรม (Abstract Theme)
    public static Image playerHandBg = new Image(ClassLoader.getSystemResource("picture/pjsk_bg/bg_unite05.png").toString());
}