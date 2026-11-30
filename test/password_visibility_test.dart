import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odyssey/auth/auth_widgets.dart';

void main() {
  testWidgets('password can be revealed while Forgot remains available', (
    tester,
  ) async {
    final controller = TextEditingController();
    addTearDown(controller.dispose);
    var resetRequested = false;
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: LineField(
            label: 'Password',
            controller: controller,
            obscure: true,
            trailing: FieldAction(
              'Forgot?',
              onTap: () => resetRequested = true,
            ),
          ),
        ),
      ),
    );
    await tester.enterText(find.byType(TextFormField), 'example-only-password');
    bool hidden() =>
        tester.widget<EditableText>(find.byType(EditableText)).obscureText;
    expect(hidden(), isTrue);
    await tester.tap(find.byTooltip('Show password'));
    await tester.pump();
    expect(hidden(), isFalse);
    expect(controller.text, 'example-only-password');
    await tester.tap(find.byTooltip('Hide password'));
    await tester.pump();
    expect(hidden(), isTrue);
    await tester.tap(find.text('Forgot?'));
    expect(resetRequested, isTrue);
    await tester.pumpWidget(const SizedBox());
  });
}
