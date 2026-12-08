import java.math.BigDecimal;

public class Main {
    public static void main(String[] args) {
        // 정수 최소 단위(원)로 계산한다
        long price = 1_990;
        long qty = 3;
        long total = price * qty;
        System.out.println(total);

        // 센트 단위 정수로 0.1 + 0.2를 정확히 계산한다
        long cents = 10 + 20;
        System.out.println(cents == 30);

        // 정수 나눗셈만으로 1,000원 단위 내림·올림·반올림 (a >= 0, b > 0일 때)
        long won = 12_345;
        long unit = 1_000;
        System.out.println(won / unit);                  // 내림
        System.out.println((won + unit - 1) / unit);     // 올림
        System.out.println((won + unit / 2) / unit);     // 반올림
        long exact = 12_000;
        System.out.println((exact + unit - 1) / unit);   // 나누어떨어지면 올림해도 그대로

        // BigDecimal은 객체이므로 J06 이후에 배우는 내용을 쓴다. 여기서는 주어진 형태를 그대로 사용한다.
        BigDecimal fromDouble = new BigDecimal(0.1);
        BigDecimal fromString = new BigDecimal("0.1");
        System.out.println(fromDouble);
        System.out.println(fromString);

        BigDecimal sum = new BigDecimal("0.1").add(new BigDecimal("0.2"));
        System.out.println(sum);
        System.out.println(sum.equals(new BigDecimal("0.3")));

        // 같은 계산을 double로 하면 오차가 보인다
        System.out.println(1.10 + 2.20);
        System.out.println(0.1 * 3);
    }
}
