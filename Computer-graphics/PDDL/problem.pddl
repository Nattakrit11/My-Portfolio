(define (problem heist-mission-1)
  (:domain museum-heist)
  
  (:objects
    lupin - character
    diamond - treasure
    backdoor lobby hallway vault - location
  )

  (:init
    ; จุดเริ่มต้น
    (at lupin backdoor)
    (stamina-ready lupin)
    (treasure-at diamond vault)
    (is-exit backdoor)

    ; กำหนดเส้นทางเชื่อมต่อกัน (ไป-กลับ)
    (connected backdoor lobby)
    (connected lobby backdoor)
    (connected lobby hallway)
    (connected hallway lobby)
    (connected hallway vault)
    (connected vault hallway)
    (connected lobby vault)
    (connected vault lobby)

    ; อุปสรรคในฉาก
    (is-crowded lobby)     ; ล็อบบี้มีนักท่องเที่ยวพลุกพล่าน (ต้องเบียด)
    (has-guard hallway)    ; โถงทางเดินมียามเฝ้า (ห้ามผ่านเด็ดขาด)
  )

  ; Goal: ขโมยเพชรให้ได้ และหนีออกทางออกให้สำเร็จ
  (:goal (and 
    (escaped lupin) 
    (holding lupin diamond)
  ))
)