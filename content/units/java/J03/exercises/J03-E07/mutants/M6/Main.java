import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int queries = sc.nextInt();
        for (int q = 0; q < queries; q++) {
            long a = sc.nextLong();
            long b = sc.nextLong();
            int count = 0;
            for (long n = a; n <= b; n++) {
                if (n < 2) {
                    continue;
                }
                boolean prime = n % 2 != 0;
                for (long i = 2; i * i <= n; i++) {
                    if (n % i == 0) {
                        prime = false;
                        break;
                    }
                }
                if (prime) {
                    count++;
                }
            }
            System.out.println(count);
        }
    }
}
