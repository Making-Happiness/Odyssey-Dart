import 'package:flutter/material.dart';
import 'package:odyssey_map/odyssey_map.dart';

void main() => runApp(const MapExample());

class MapExample extends StatelessWidget {
  const MapExample({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'Odyssey Map',
    debugShowCheckedModeBanner: false,
    theme: ThemeData(
      fontFamily: 'packages/odyssey_map/OdysseyMapSans',
      colorScheme: ColorScheme.fromSeed(
        seedColor: const Color(0xFFC6F432),
        surface: const Color(0xFFF2F7EC),
      ),
      useMaterial3: true,
    ),
    home: const Scaffold(body: SafeArea(child: OdysseyMapScreen())),
  );
}
