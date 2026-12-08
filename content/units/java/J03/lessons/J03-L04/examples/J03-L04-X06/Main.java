import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        long sum = 0;
        for (int i = 0; i < n; i++) {
            sum += sc.nextInt();
            System.out.println(i + "번째까지 합=" + sum);
        }
        System.out.println("합=" + sum);
    }
}
