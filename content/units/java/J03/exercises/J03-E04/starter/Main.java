import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int a = sc.nextInt();
        int b = sc.nextInt();

        int count = 0;
        int sum = 0;
        int n = a;
        while (n < b) {
            if (n % 3 == 0) {
                continue;
            }
            count++;
            sum += n;
            n++;
        }
        System.out.println(count + " " + sum);
    }
}
