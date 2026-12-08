package util;

public class Receipt {
    // "품목 : 가격원" 형태의 한 줄을 만든다.
    public static String line(String item, int price) {
        return item + " : " + price + "원";
    }

    // 가격에 10%를 더한 세금 포함 가격을 돌려준다. 소수점 아래는 버린다.
    public static int withTax(int price) {
        return price + price / 10;
    }
}
