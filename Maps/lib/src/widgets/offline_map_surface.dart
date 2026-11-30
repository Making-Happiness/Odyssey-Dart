import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import '../layers/offline_tile_layer.dart';
import '../models/map_pin.dart';
import '../services/offline_map_data.dart';
import 'map_controls.dart';
import 'map_pin_actions.dart';
import 'map_pin_layer.dart';
import 'offline_feedback.dart';
import 'offline_search.dart';
import '../layers/travel_places_layer.dart';
import 'travel_places_controls.dart';
import 'travel_place_details.dart';
import '../services/route_planner.dart';
import '../models/walking_route.dart';
import '../layers/planned_route_layer.dart';
import 'route_overlays.dart';
export 'offline_pack_state.dart';

class OfflineMapSurface extends StatelessWidget {
  const OfflineMapSurface({
    super.key,
    required this.controller,
    required this.planner,
    required this.options,
    required this.data,
    required this.actions,
    required this.layers,
    required this.showZoomControls,
    required this.controlsTop,
    required this.attributionBottom,
    this.candidate,
  });
  final MapController controller;
  final RoutePlanner planner;
  final MapOptions options;
  final OfflineMapData data;
  final MapPinActions actions;
  final List<Widget> layers;
  final bool showZoomControls;
  final double controlsTop;
  final double attributionBottom;
  final MapPin? candidate;

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: planner,
    builder: (context, _) => TravelPlacesScope(
      assets: data.assets!,
      builder: (context, atlas) => Stack(
        children: [
          FlutterMap(
            mapController: controller,
            options: options,
            children: [
              OfflineTileLayer(
                key: ObjectKey(data.source),
                source: data.source!,
              ),
              TravelPlacesLayer(
                atlas: atlas,
                controller: controller,
                onSelected: (item) async {
                  final save = await showTravelPlace(context, item);
                  if (save == TravelPlaceAction.save && context.mounted) {
                    actions.selectPlace(context, item.place);
                  } else if (save != null && context.mounted) {
                    planner.setEndpoint(
                      save == TravelPlaceAction.from,
                      RouteEndpoint(item.place.name, item.place.point),
                    );
                  }
                },
              ),
              ...layers,
              PlannedRouteLayer(planner: planner),
              MapPinLayer(
                pins: data.pins,
                candidate: candidate,
                onTap: (pin) => actions.edit(context, pin.point, existing: pin),
              ),
            ],
          ),
          Positioned(
            top: controlsTop + 64,
            left: 16,
            right: 80,
            child: TravelPlacesControls(
              atlas: atlas,
              onDirections: planner.open,
            ),
          ),
          Positioned(
            top: controlsTop,
            left: 16,
            right: 80,
            child: Align(
              alignment: Alignment.centerLeft,
              child: SizedBox(
                width: 620,
                child: OfflineSearch(
                  key: ObjectKey(data.places),
                  index: data.places!,
                  pinCount: data.pins.length,
                  onSelected: (place) => actions.selectPlace(context, place),
                  onSavedPins: () => actions.saved(context),
                ),
              ),
            ),
          ),
          ...routeOverlays(context, planner, data, controlsTop),
          if (showZoomControls)
            Positioned(
              top: controlsTop + 64,
              right: 16,
              child: MapZoomButtons(controller: controller),
            ),
          if (!planner.opened)
            Positioned(
              left: 16,
              right: 16,
              bottom: attributionBottom + 36,
              child: Align(
                alignment: Alignment.centerLeft,
                child: OfflineFeedback(
                  source: data.source!,
                  onRetry: data.load,
                ),
              ),
            ),
          Positioned(
            left: 16,
            right: 16,
            bottom: planner.opened ? 90 : attributionBottom,
            child: const Align(
              alignment: Alignment.centerLeft,
              child: MapAttribution(),
            ),
          ),
        ],
      ),
    ),
  );
}
