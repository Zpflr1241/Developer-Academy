package app;

import java.util.Scanner;
import util.Receipt;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String item = sc.next();
        int price = sc.nextInt();
        System.out.println(Receipt.line(item, Receipt.withTax(price)));
        System.out.println("세금 포함: " + Receipt.withTax(price) + "원");
    }
}
