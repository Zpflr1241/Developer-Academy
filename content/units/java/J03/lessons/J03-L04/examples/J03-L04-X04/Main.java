import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int count = 0;
        long sum = 0;
        while (sc.hasNextInt()) {
            int v = sc.nextInt();
            count++;
            sum += v;
        }
        System.out.println("개수=" + count + " 합=" + sum);
    }
}
