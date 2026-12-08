public class Main {
    public static void main(String[] args) {
        String item = "커피";
        int count = 3;
        long total = 13500;
        double rate = 3.14159;

        System.out.println("println은 출력 뒤에 줄을 바꾼다");
        System.out.print("print는 ");
        System.out.print("줄을 바꾸지 않는다");
        System.out.println();                       // 빈 println은 줄바꿈만 출력한다

        // printf: 서식 문자열의 지정자 자리에 뒤의 값들이 순서대로 들어간다
        System.out.printf("%s %d잔, 합계 %d원%n", item, count, total);
        System.out.printf("소수 둘째 자리까지: %.2f%n", rate);
        System.out.printf("자릿수를 채운다: %.2f%n", 2.5);
        System.out.printf("100%%를 출력하려면 %%를 두 번 쓴다%n");
    }
}
