import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String first = sc.nextLine();
        String second = sc.nextLine();
        int a = Integer.parseInt(first);     // 문자열을 int로 바꾼다
        System.out.println("첫 값: " + a);
        int b = Integer.parseInt(second);
        System.out.println("합계: " + (a + b));
    }
}
