module ConnectedRide
{
    sequence<byte> ByteSeq;
    sequence<string> StringSeq;

    struct VehicleIdentity {
        int vehicleType; ByteSeq vehicleId;
    };
    struct DateTime { short year; byte month; byte day; byte hour; byte minute; byte second; };

    enum SpeedUnit { SUKmh, SUMph };
    enum MotorbikeType { MBTUnknown, MBTSport, MBTAdventure, MBTTouring, MBTRoadster, MBTElectric };
    enum Gear { GUnknown, G1, G2, G3, G4, G5, G6, GNeutral };
    enum SystemState { SSUnknown, SSOff, SSStandby, SSOn };
    enum Damping { DUnknown };
    enum SpringPreload { SPUnknown };

    exception ExceptionBase { string description; };
    exception NotAuthorisedException extends ExceptionBase { string requiredCapability; };
    exception SessionExistsException extends ExceptionBase {};
    exception DataException extends ExceptionBase {};
    exception NotAuthorisedDataException extends DataException { string attribute; };

    class UpdatePolicy { StringSeq subscribedAttributes; int intervalMs; };
    class Mutable { optional(1) UpdatePolicy updatePolicy; };
    class MutableInteger extends Mutable { optional(1) int value; };
    class MutableFloat extends Mutable { optional(1) float value; };
    class MutableGear extends Mutable { optional(1) Gear value; };
    class MutableSystemState extends Mutable { optional(1) SystemState value; };
    class MutableDateTime extends Mutable { optional(1) DateTime value; };
    class Kmh extends MutableFloat {};
    class Km extends MutableFloat {};
    class Percent extends MutableFloat {};
    class L100km extends MutableFloat {};
    class KWh100km extends MutableFloat {};
    class Celsius extends MutableFloat {};
    class Mps2 extends MutableFloat {};
    class ArcDegree extends MutableFloat {};
    class Bar extends MutableFloat {};
    class Rpm extends MutableInteger {};
    class Minute extends MutableInteger {};
    class MotorbikeDataSystem {
        optional(1) MutableDateTime dateTime;
        optional(2) MutableDateTime nextServiceDueDate;
        optional(3) Km distanceToNextService;
    };
    class MotorbikeDataEnergy {
        optional(1) Percent energyLevel;
        optional(2) Minute chargingTimeEstimationElectric;
        optional(3) L100km actualConsumptionCombustion;
        optional(4) KWh100km averageConsumptionElectric;
        optional(5) L100km averageConsumptionCombustion;
        optional(6) L100km averageConsumptionForRangeCalculationCombustion;
        optional(7) Km range;
    };
    class MotorbikeDataRiding {
        optional(1) Kmh vehicleSpeed;
        optional(2) Km trip1;
        optional(3) Km trip2;
        optional(4) Km totalMileage;
        optional(5) Percent throttleValue;
        optional(6) MutableGear gear;
        optional(7) Rpm engineSpeed;
        optional(8) MutableSystemState absBraking;
        optional(9) MutableSystemState ascControl;
        optional(10) Damping damping;
        optional(11) SpringPreload springPreload;
    };
    class MotorbikeDataSensors {
        optional(1) Celsius outsideTemperature;
        optional(2) Mps2 accelerationLongitudinal;
        optional(3) Mps2 accelerationLateral;
        optional(4) ArcDegree bankingAngle;
        optional(5) Celsius engineTemperature;
        optional(6) Bar breakPressureFront;
        optional(7) Bar breakPressureRear;
        optional(8) Bar tirePressureFront;
        optional(9) Bar tirePressureRear;
        optional(10) Mps2 accelerationVertical;
    };
    class MotorbikeData {
        optional(1) MotorbikeDataSystem system;
        optional(2) MotorbikeDataEnergy energy;
        optional(3) MotorbikeDataRiding riding;
        optional(4) MotorbikeDataSensors sensors;
    };
    class LogisticBikeData {
        string vinNumber;
        StringSeq saCodeList;
        int colorCode;
        string hardwareVersion;
        string softwareVersion;
        string hardwareSerialNumber;
        string customerPartNumber;
        SpeedUnit speedUnit;
        MotorbikeType motorbikeType;
        DateTime currentSystemTime;
    };

    interface MotorbikeDataService_App {
        void notify(MotorbikeData updated);
    };
    interface MotorbikeDataService_Vehicle {
        idempotent MotorbikeData get(MotorbikeData mask) throws NotAuthorisedDataException;
        idempotent MotorbikeData getSubscriptionStatus();
    };
    interface SessionFactory {};
    interface SessionFactory_Vehicle extends SessionFactory {
        idempotent LogisticBikeData getLogisticBikeData();
        idempotent VehicleIdentity getProperties();
        MotorbikeDataService_Vehicle* createDataSession(MotorbikeDataService_App* appCallback, ByteSeq policy) throws NotAuthorisedException, SessionExistsException;
        idempotent void destroyDataSession();
    };
};
