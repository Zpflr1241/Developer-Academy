import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int a = sc.nextInt();
        int b = sc.nextInt();

        int count = 0;
        int sum = 0;
        int n = a;
        // 불변식: count, sum은 a 이상 n 미만의 3의 배수가 아닌 수의 개수와 합이다
        // 줄어드는 양: b - n + 1 (매 바퀴 n이 정확히 1 늘어난다)
        while (n <= b) {
            if (n % 3 == 0) {
                n++;
                continue;
            }
            count++;
            sum += n;
            n++;
        }
        if (b % 3 != 0) {
            count++;
            sum += b;
        }
        System.out.println(count + " " + sum);
    }
}
