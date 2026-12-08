/**
 * 과학관 입장료와 주문 상태를 정하는 메서드 모음.
 * 동작은 올바르고 테스트도 통과하지만 조건이 깊게 중첩되고 같은 조건이 여러 분기에 반복된다.
 * 공개된 동작(모든 입력의 결과)을 바꾸지 말고 구조만 개선한다.
 */
public class FlowCleanup {

    // 입장료(원). 입력이 올바르지 않으면 -1.
    public static int admissionFee(int age, int day, boolean member) {
        int fee = -1;
        if (age >= 0) {
            if (day >= 1 && day <= 7) {
                if (age < 4) {
                    fee = 0;
                } else {
                    if (age < 65) {
                        if (age < 13) {
                            if (day >= 6) {
                                if (member) {
                                    fee = 6000;
                                } else {
                                    fee = 7000;
                                }
                            } else {
                                if (member) {
                                    fee = 4000;
                                } else {
                                    fee = 5000;
                                }
                            }
                        } else {
                            if (day >= 6) {
                                if (member) {
                                    fee = 11000;
                                } else {
                                    fee = 12000;
                                }
                            } else {
                                if (member) {
                                    fee = 9000;
                                } else {
                                    fee = 10000;
                                }
                            }
                        }
                    } else {
                        fee = 3000;
                    }
                }
            }
        }
        return fee;
    }

    // 주문 상태 문구.
    public static String orderStatus(int stage, boolean paid, boolean inStock) {
        String text;
        if (stage >= 0 && stage <= 3) {
            if (stage == 3) {
                text = "배송 완료";
            } else {
                if (paid) {
                    if (stage == 0) {
                        if (inStock) {
                            text = "출고 준비";
                        } else {
                            text = "재고 대기";
                        }
                    } else {
                        if (stage == 1) {
                            text = "포장 중";
                        } else {
                            text = "배송 중";
                        }
                    }
                } else {
                    text = "결제 대기";
                }
            }
        } else {
            text = "알 수 없음";
        }
        return text;
    }
}
