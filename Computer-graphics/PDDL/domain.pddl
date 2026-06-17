(define (domain museum-heist)
  (:requirements :strips :typing)
  (:types character location treasure)

  (:predicates
    (at ?c - character ?l - location)           ; ตัวละครอยู่ที่ไหน
    (treasure-at ?t - treasure ?l - location)   ; สมบัติอยู่ที่ไหน
    (holding ?c - character ?t - treasure)      ; ถือสมบัติอยู่หรือไม่
    (connected ?l1 ?l2 - location)              ; จุดที่เชื่อมต่อกัน (เดินหากันได้)
    (is-crowded ?l - location)                  ; มีฝูงชนอยู่ไหม
    (has-guard ?l - location)                   ; มียามเฝ้าอยู่ไหม
    (stamina-ready ?c - character)              ; มีแรงวิ่งหรือไม่
    (is-exit ?l - location)                     ; เป็นทางออกหรือไม่
    (escaped ?c - character)                    ; หนีสำเร็จหรือยัง
  )

  ;; Action 1: แอบเดินเงียบๆ (ใช้ได้เมื่อทางสะดวก ไม่มียาม ไม่มีฝูงชน)
  (:action sneak
    :parameters (?c - character ?from ?to - location)
    :precondition (and (at ?c ?from) (connected ?from ?to) (not (is-crowded ?to)) (not (has-guard ?to)))
    :effect (and (at ?c ?to) (not (at ?c ?from)))
  )

  ;; Action 2: วิ่งเบียดฝูงชน (ต้องใช้ Stamina และห้องนั้นห้ามมียาม)
  (:action dash-through-crowd
    :parameters (?c - character ?from ?to - location)
    :precondition (and (at ?c ?from) (connected ?from ?to) (is-crowded ?to) (not (has-guard ?to)) (stamina-ready ?c))
    :effect (and (at ?c ?to) (not (at ?c ?from)) (not (stamina-ready ?c)))
  )

  ;; Action 3: ขโมยสมบัติ
  (:action steal-treasure
    :parameters (?c - character ?t - treasure ?l - location)
    :precondition (and (at ?c ?l) (treasure-at ?t ?l))
    :effect (and (holding ?c ?t) (not (treasure-at ?t ?l)))
  )

  ;; Action 4: พักฟื้นพลังกาย (เพื่อฟื้น Stamina ไว้ใช้วิ่งชนฝูงชนต่อ)
  (:action rest
    :parameters (?c - character ?l - location)
    :precondition (and (at ?c ?l) (not (stamina-ready ?c)) (not (has-guard ?l)))
    :effect (stamina-ready ?c)
  )

  ;; Action 5: หลบหนีออกจากพื้นที่
  (:action escape-building
    :parameters (?c - character ?l - location)
    :precondition (and (at ?c ?l) (is-exit ?l))
    :effect (escaped ?c)
  )
)