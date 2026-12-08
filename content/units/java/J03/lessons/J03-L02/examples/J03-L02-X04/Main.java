import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();

        int rest = n;       // 아직 처리하지 않은 앞쪽 자릿수
        int digitSum = 0;   // 처리한 자릿수의 합
        int reversed = 0;   // 처리한 자릿수를 거꾸로 이어 붙인 수
        while (rest > 0) {
            int digit = rest % 10;
            digitSum += digit;
            reversed = reversed * 10 + digit;
            rest /= 10;
            System.out.println("digit=" + digit + " rest=" + rest + " sum=" + digitSum + " reversed=" + reversed);
        }
        System.out.println(n + " -> 자릿수 합 " + digitSum + ", 뒤집은 수 " + reversed);
    }
}
